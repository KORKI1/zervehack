"""Bias modeling and arbitrage detection for Polymarket prediction markets.

This module implements the core analytical logic for the "Prediction Market
Bias & Arbitrage Detector". Unlike the previous implementation, it explicitly
uses Polymarket's ``outcomePrices`` (market-implied probabilities) and compares
them against a news-sentiment-derived expected probability to produce a
calibration gap. The gap, weighted by mention volume confidence, yields a
normalized ``bias_score`` in ``[0, 100]`` that drives arbitrage flagging.

The scoring pipeline (detailed in :func:`compute_bias_for_market`):

1. Parse Polymarket's market-implied YES probability.
2. Run news sentiment analysis for the market question.
3. Map sentiment polarity into a sentiment-implied YES probability using a
   linear model, ``0.5 + polarity * 0.3``.
4. Compute the absolute calibration gap between market- and sentiment-implied
   probabilities.
5. Weight the gap by a log-scaled mention volume confidence.
6. Flag as an arbitrage opportunity when ``bias_score >= 15``.

The module is designed with dependency injection for testability and uses
``ThreadPoolExecutor`` for parallel sentiment retrieval. Sentiment results are
cached per-call (local dict) to keep the module free of global state and safe
under concurrent Streamlit sessions.
"""

from __future__ import annotations

import logging
import math
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional

import pandas as pd
import requests

# Import dual path compatibility: both running as package and as script.
try:  # pragma: no cover - import path fallback
    from data.polymarket_client import PolymarketClient
    from data.sentiment_analyzer import NewsSentimentAnalyzer
except ImportError:  # pragma: no cover - import path fallback
    from zervehack.data.polymarket_client import PolymarketClient  # type: ignore
    from zervehack.data.sentiment_analyzer import NewsSentimentAnalyzer  # type: ignore


logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Constants (tunable without touching logic)
# --------------------------------------------------------------------------- #

#: Maps polarity in [-1, 1] to an implied YES probability via
#: ``0.5 + polarity * SENTIMENT_PROB_SLOPE``. 0.3 constrains it to [0.2, 0.8].
SENTIMENT_PROB_SLOPE: float = 0.3

#: Saturation point for mention volume in the log-confidence curve.
#: A market with ~20 relevant news mentions reaches full confidence (1.0).
CONFIDENCE_VOLUME_SATURATION: int = 20

#: Minimum bias_score (in the 0..100 range) to flag an arbitrage opportunity.
#: 15 => the market and sentiment expectation disagree by ~15 percentage points
#: with full volume confidence, or proportionally more at lower confidence.
ARBITRAGE_THRESHOLD: float = 15.0

#: Absolute probability delta beyond which we generate a directional rationale.
DIRECTIONAL_GAP_THRESHOLD: float = 0.15

#: Default parallelism for sentiment fetching.
DEFAULT_MAX_WORKERS: int = 5

#: Default YES probability used when Polymarket provides no parsed prices.
FALLBACK_YES_PROB: float = 0.5


# --------------------------------------------------------------------------- #
# Sentiment helpers (stateless, DI-friendly)
# --------------------------------------------------------------------------- #

def _compute_sentiment(analyzer: NewsSentimentAnalyzer, question: str) -> Dict[str, Any]:
    """Run the injected analyzer on a market question.

    Delegates keyword extraction to the analyzer when possible so the improved
    noun-phrase / stopword logic in :class:`NewsSentimentAnalyzer` is honored
    rather than bypassed with a crude ``question.split()[:4]``.

    Parameters
    ----------
    analyzer : NewsSentimentAnalyzer
        Analyzer instance supplying ``get_news_sentiment`` (and optionally
        ``_extract_keywords``).
    question : str
        The market question text.

    Returns
    -------
    dict
        Dictionary with keys ``polarity`` (float), ``mentions`` (int), and
        ``is_valid`` (bool).
    """
    if hasattr(analyzer, "_extract_keywords"):
        keywords = analyzer._extract_keywords(question)
    else:
        keywords = question  # analyzer will handle the raw question

    result = analyzer.get_news_sentiment(keywords, limit=15)
    return {
        "polarity": float(result.get("avg_sentiment_polarity", 0.0) or 0.0),
        "mentions": int(result.get("mention_volume", 0) or 0),
        "is_valid": bool(result.get("is_valid", True)),
    }


# --------------------------------------------------------------------------- #
# Core scoring primitives
# --------------------------------------------------------------------------- #

def sentiment_to_implied_prob(polarity: float) -> float:
    """Convert a sentiment polarity to a sentiment-implied YES probability.

    Uses the linear mapping ``0.5 + polarity * SENTIMENT_PROB_SLOPE`` which
    confines the output to ``[0.5 - SENTIMENT_PROB_SLOPE, 0.5 + SENTIMENT_PROB_SLOPE]``
    (by default ``[0.2, 0.8]``). This intentionally avoids the degenerate
    0/1 extremes — news sentiment alone should never imply certainty.

    Parameters
    ----------
    polarity : float
        Average sentiment polarity in ``[-1, 1]``. Values outside the range
        are clamped.

    Returns
    -------
    float
        Sentiment-implied YES probability in ``[1 - slope, slope] ⊂ [0, 1]``.
    """
    clamped = max(-1.0, min(1.0, float(polarity)))
    return 0.5 + clamped * SENTIMENT_PROB_SLOPE


def volume_confidence(mention_volume: int) -> float:
    """Compute a ``[0, 1]`` confidence weight from mention volume.

    A log1p curve is used so confidence rises steeply for the first few
    mentions and saturates near the configured ceiling
    (:data:`CONFIDENCE_VOLUME_SATURATION`).

    Parameters
    ----------
    mention_volume : int
        Number of news mentions observed.

    Returns
    -------
    float
        Confidence in ``[0, 1]``.
    """
    if mention_volume <= 0:
        return 0.0
    return min(
        1.0,
        math.log1p(mention_volume) / math.log1p(CONFIDENCE_VOLUME_SATURATION),
    )


def _yes_prob_from_market(market_implied_prob: Any) -> float:
    """Extract a YES probability from a parsed ``market_implied_prob`` list.

    Parameters
    ----------
    market_implied_prob : Any
        Either a list/tuple of floats (first element = YES) or a scalar/None.

    Returns
    -------
    float
        The YES probability, defaulting to :data:`FALLBACK_YES_PROB` when the
        input is empty or malformed.
    """
    if isinstance(market_implied_prob, (list, tuple)) and len(market_implied_prob) >= 1:
        try:
            return float(market_implied_prob[0])
        except (TypeError, ValueError):
            return FALLBACK_YES_PROB
    return FALLBACK_YES_PROB


def _build_rationale(market_yes_prob: float, polarity: float, sentiment_yes_prob: float) -> str:
    """Produce a one-line human-readable rationale for the arbitrage signal.

    Parameters
    ----------
    market_yes_prob : float
        Polymarket-implied YES probability.
    polarity : float
        News sentiment polarity.
    sentiment_yes_prob : float
        Sentiment-implied YES probability.

    Returns
    -------
    str
        Korean one-liner explaining the direction of disagreement.
    """
    if market_yes_prob > sentiment_yes_prob + DIRECTIONAL_GAP_THRESHOLD:
        return (
            f"시장은 YES {market_yes_prob:.0%}로 과열. "
            f"뉴스 감성({polarity:+.2f})은 더 신중."
        )
    if market_yes_prob < sentiment_yes_prob - DIRECTIONAL_GAP_THRESHOLD:
        return (
            f"시장은 YES {market_yes_prob:.0%}로 과소평가. "
            f"뉴스 감성({polarity:+.2f})은 낙관적."
        )
    return "시장과 감성이 정렬됨. 차익 기회 약함."


def compute_bias_for_market(
    question: str,
    market_implied_prob: List[float],
    sentiment: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Compute all bias/arbitrage signals for a single market.

    Parameters
    ----------
    question : str
        The market question (used only for the rationale string now).
    market_implied_prob : list of float
        Parsed Polymarket ``outcomePrices`` where index 0 is the YES price.
    sentiment : dict, optional
        Pre-fetched sentiment payload shaped like the return of
        :func:`_compute_sentiment` (keys ``polarity``, ``mentions``,
        ``is_valid``). When omitted, a neutral sentiment is assumed so this
        function remains pure and testable without network access.

    Returns
    -------
    dict
        Dictionary with keys: ``yes_prob``, ``sentiment_polarity``,
        ``mention_volume``, ``calibration_gap``, ``bias_score``,
        ``is_arbitrage_opportunity``, ``rationale``.
    """
    if sentiment is None:
        sentiment = {"polarity": 0.0, "mentions": 0, "is_valid": False}

    # ``question`` is retained in the signature for API stability (callers
    # and tests pass it positionally); it is not currently needed for
    # scoring since sentiment is now pre-fetched by the orchestrator.
    del question  # intentional: parameter reserved for future use

    polarity = float(sentiment.get("polarity", 0.0) or 0.0)
    mention_volume = int(sentiment.get("mentions", 0) or 0)

    yes_prob = _yes_prob_from_market(market_implied_prob)
    sentiment_yes_prob = sentiment_to_implied_prob(polarity)

    calibration_gap = abs(yes_prob - sentiment_yes_prob)
    confidence = volume_confidence(mention_volume)
    bias_score = round(calibration_gap * confidence * 100.0, 2)

    return {
        "yes_prob": yes_prob,
        "sentiment_polarity": round(polarity, 4),
        "mention_volume": mention_volume,
        "calibration_gap": round(calibration_gap, 4),
        "bias_score": bias_score,
        "is_arbitrage_opportunity": bias_score >= ARBITRAGE_THRESHOLD,
        "rationale": _build_rationale(yes_prob, polarity, sentiment_yes_prob),
    }


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #

def get_market_analysis(
    limit: int = 5,
    client: Optional[PolymarketClient] = None,
    analyzer: Optional[NewsSentimentAnalyzer] = None,
    max_workers: int = DEFAULT_MAX_WORKERS,
    **legacy_kwargs: Any,
) -> pd.DataFrame:
    """Fetch top Polymarket markets and enrich them with bias/arbitrage signals.

    Parameters
    ----------
    limit : int, default=5
        Maximum number of markets to analyze.
    client : PolymarketClient, optional
        Injected Polymarket client. If ``None``, a default client is created.
        For backward compatibility, the legacy keyword ``polymarket_client``
        is also accepted.
    analyzer : NewsSentimentAnalyzer, optional
        Injected sentiment analyzer. If ``None``, the default analyzer is used.
        For backward compatibility, the legacy keyword ``sentiment_analyzer``
        is also accepted.
    max_workers : int, default=5
        Number of worker threads for parallel sentiment fetching.
    **legacy_kwargs
        Backwards-compatible aliases ``polymarket_client`` and
        ``sentiment_analyzer`` used by older test fixtures.

    Returns
    -------
    pandas.DataFrame
        A DataFrame with columns:
        ``question``, ``volume``, ``market_implied_prob``, ``yes_prob``,
        ``sentiment_polarity``, ``mention_volume``, ``calibration_gap``,
        ``bias_score``, ``is_arbitrage_opportunity``, ``rationale``.
        Sorted by ``bias_score`` descending. Returns an empty DataFrame with
        the expected schema if no markets are available.

    Notes
    -----
    The field ``calibration_gap`` in the returned DataFrame is the absolute
    difference between the market-implied probability and the
    sentiment-derived expected probability. In strict statistical parlance
    this is a *signal divergence*, not a Brier/reliability calibration.
    The name is kept for API stability; interpret it as
    ``|market_belief − sentiment_belief|``.

    Implementation notes:

    - Uses :class:`concurrent.futures.ThreadPoolExecutor` to parallelize
      sentiment fetches across markets.
    - Sentiment results are memoized per-call in a **local** dict rather than
      via ``functools.lru_cache``, so there is no cross-session state and no
      risk of a stale analyzer leaking results across calls.
    - Transient failures are *not* cached: a temporary network error for a
      question will be retried on the next invocation.
    """
    # Accept legacy kwarg names for test compatibility.
    if "polymarket_client" in legacy_kwargs:
        client = client or legacy_kwargs.pop("polymarket_client")
    if "sentiment_analyzer" in legacy_kwargs:
        analyzer = analyzer or legacy_kwargs.pop("sentiment_analyzer")
    if legacy_kwargs:
        logger.debug("Ignoring unknown legacy kwargs: %s", list(legacy_kwargs))

    client = client or PolymarketClient()
    analyzer = analyzer or NewsSentimentAnalyzer()

    logger.info("Fetching top %d active markets from Polymarket...", limit)
    df = client.get_top_markets_df(limit=limit)

    expected_columns = [
        "question",
        "volume",
        "market_implied_prob",
        "yes_prob",
        "sentiment_polarity",
        "mention_volume",
        "calibration_gap",
        "bias_score",
        "is_arbitrage_opportunity",
        "rationale",
    ]

    if df is None or df.empty:
        logger.warning("PolymarketClient returned no markets.")
        return pd.DataFrame(columns=expected_columns)

    # Ensure required upstream columns exist.
    if "market_implied_prob" not in df.columns:
        logger.warning(
            "Upstream DataFrame missing 'market_implied_prob'; defaulting to [0.5, 0.5]."
        )
        df = df.copy()
        df["market_implied_prob"] = [[FALLBACK_YES_PROB, 1 - FALLBACK_YES_PROB]] * len(df)
    if "volume" not in df.columns:
        df = df.copy()
        df["volume"] = 0.0

    logger.info(
        "Computing bias scores for %d markets (max_workers=%d)...",
        len(df),
        max_workers,
    )

    # --- Per-call sentiment cache ---------------------------------------- #
    # Local dict keyed by question text. Thread-safe because dict insertions
    # are atomic in CPython and each question only triggers one network call
    # in practice thanks to the membership check inside ``fetch_sentiment``.
    sentiment_cache: Dict[str, Dict[str, Any]] = {}

    def fetch_sentiment(question: str) -> Dict[str, Any]:
        """Fetch sentiment for ``question`` with memoization and no failure caching."""
        if question in sentiment_cache:
            return sentiment_cache[question]
        try:
            result = _compute_sentiment(analyzer, question)
            sentiment_cache[question] = result
            return result
        except (requests.RequestException, ValueError, KeyError) as exc:
            logger.warning(
                "Sentiment fetch failed for %s: %s", question[:40], exc
            )
            # DO NOT cache failures — return neutral but allow a retry
            # on any subsequent call to this function.
            return {"polarity": 0.0, "mentions": 0, "is_valid": False}

    # --- Parallel sentiment retrieval ------------------------------------ #
    questions: List[str] = [str(q) for q in df["question"].tolist()]
    index_values = list(df.index)
    sentiments: List[Dict[str, Any]] = [
        {"polarity": 0.0, "mentions": 0, "is_valid": False}
    ] * len(df)

    with ThreadPoolExecutor(max_workers=max(1, int(max_workers))) as executor:
        future_to_pos = {
            executor.submit(fetch_sentiment, q): pos
            for pos, q in enumerate(questions)
        }
        for future in as_completed(future_to_pos):
            pos = future_to_pos[future]
            try:
                sentiments[pos] = future.result()
            except (requests.RequestException, ValueError, KeyError) as exc:
                logger.warning(
                    "Sentiment future failed for %s: %s", questions[pos][:40], exc
                )

    # --- Deterministic per-market scoring -------------------------------- #
    rows: List[Dict[str, Any]] = []
    for pos in range(len(df)):
        row = df.iloc[pos]
        rows.append(
            compute_bias_for_market(
                question=questions[pos],
                market_implied_prob=row["market_implied_prob"],
                sentiment=sentiments[pos],
            )
        )

    bias_df = pd.DataFrame(rows, index=index_values)
    final_df = pd.concat(
        [df.reset_index(drop=True), bias_df.reset_index(drop=True)], axis=1
    )

    # Deduplicate columns in case both sides contain e.g. 'yes_prob'.
    final_df = final_df.loc[:, ~final_df.columns.duplicated()]

    # Ensure every expected column exists, preserving any extras from upstream.
    for col in expected_columns:
        if col not in final_df.columns:
            final_df[col] = None

    final_df = final_df.sort_values(by="bias_score", ascending=False).reset_index(drop=True)

    # Put expected columns first, then any extras (e.g. slug, id) afterwards.
    extras = [c for c in final_df.columns if c not in expected_columns]
    final_df = final_df[expected_columns + extras]

    logger.info(
        "Scored %d markets; %d flagged as arbitrage opportunities.",
        len(final_df),
        int(final_df["is_arbitrage_opportunity"].sum()),
    )
    return final_df


# --------------------------------------------------------------------------- #
# Backtest stub
# --------------------------------------------------------------------------- #

def backtest_bias_signal(
    historical_df: Optional[pd.DataFrame] = None,
) -> Dict[str, Any]:
    """Summarize the bias signal distribution over a historical DataFrame.

    Minimal statistics when no ground truth is available.

    Without resolved-market data, we cannot compute true precision/recall.
    This returns descriptive statistics of the current signal distribution,
    which at least characterizes the detector's selectivity.

    TODO
    ----
    Validate against Polymarket resolved markets API: for each historical row,
    fetch the final resolved outcome (YES/NO), then compute precision/recall
    of the ``is_arbitrage_opportunity`` flag against realized market moves.

    Parameters
    ----------
    historical_df : pandas.DataFrame, optional
        Output of :func:`get_market_analysis` (must contain ``bias_score``,
        ``is_arbitrage_opportunity``, and ``calibration_gap`` columns). When
        ``None`` or empty, a ``no-data`` status payload is returned so the
        function can be called without arguments in smoke tests.

    Returns
    -------
    dict
        Summary statistics of the bias signal across the input DataFrame.
    """
    if historical_df is None or historical_df.empty:
        return {
            "total_markets": 0,
            "flagged_count": 0,
            "mean_bias_score": 0.0,
            "status": "no-data",
        }

    return {
        "total_markets": len(historical_df),
        "flagged_count": int(historical_df["is_arbitrage_opportunity"].sum()),
        "mean_bias_score": float(historical_df["bias_score"].mean()),
        "calibration_gap_distribution": historical_df["calibration_gap"].describe().to_dict(),
        "status": "descriptive-only",
    }
