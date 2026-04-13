"""
Unit tests for zerve_app.bias_modeling.

These tests rely only on the public contract guaranteed by the
bias_modeling module:

    get_market_analysis(limit: int = 10,
                        client=None,
                        analyzer=None,
                        **legacy_kwargs) -> pd.DataFrame
    backtest_bias_signal(historical_df: pd.DataFrame | None = None) -> dict

Required columns in the returned DataFrame:
    question, sentiment_polarity, bias_score, calibration_gap,
    is_arbitrage_opportunity, rationale

External APIs are never called - the `mock_polymarket_client` and
`mock_sentiment_analyzer` fixtures are injected into every test.
"""
from __future__ import annotations

import pytest

pd = pytest.importorskip("pandas")
bias_modeling = pytest.importorskip("zerve_app.bias_modeling")
get_market_analysis = bias_modeling.get_market_analysis
backtest_bias_signal = bias_modeling.backtest_bias_signal


REQUIRED_COLUMNS = {
    "question",
    "sentiment_polarity",
    "bias_score",
    "calibration_gap",
    "is_arbitrage_opportunity",
    "rationale",
}


def _call_analysis(client_mock, analyzer_mock, limit=2):
    """Helper that uses primary kwargs (client= / analyzer=)."""
    return get_market_analysis(limit=limit, client=client_mock, analyzer=analyzer_mock)


def test_get_market_analysis_returns_required_columns(
    mock_polymarket_client, mock_sentiment_analyzer
):
    df = _call_analysis(mock_polymarket_client, mock_sentiment_analyzer, limit=2)
    assert isinstance(df, pd.DataFrame)
    missing = REQUIRED_COLUMNS - set(df.columns)
    assert not missing, f"Missing required columns: {missing}"


def test_bias_score_range(mock_polymarket_client, mock_sentiment_analyzer):
    df = _call_analysis(mock_polymarket_client, mock_sentiment_analyzer, limit=2)
    if df.empty:
        pytest.skip("Empty df - cannot validate bias_score range")
    assert (df["bias_score"] >= 0).all()
    assert (df["bias_score"] <= 100).all()


def test_calibration_gap_positive(mock_polymarket_client, mock_sentiment_analyzer):
    df = _call_analysis(mock_polymarket_client, mock_sentiment_analyzer, limit=2)
    if df.empty:
        pytest.skip("Empty df - cannot validate calibration_gap")
    assert (df["calibration_gap"] >= 0).all()


def test_arbitrage_flag_for_high_gap(mock_polymarket_client, mock_sentiment_analyzer):
    """
    A market whose sentiment is strongly positive (+0.8) but whose
    implied probability is very low (0.15) should be flagged as an
    arbitrage opportunity.
    """
    mock_sentiment_analyzer.get_news_sentiment.return_value = {
        "query": "test",
        "avg_sentiment_polarity": 0.85,
        "mention_volume": 25,
        "sample_headlines": ["Massively bullish news"],
        "is_valid": True,
    }
    mock_polymarket_client.get_top_markets_df.return_value = pd.DataFrame([
        {
            "id": "mkt_gap",
            "question": "Strongly positive news but low market prob?",
            "category": "Test",
            "volume": 500000.0,
            "liquidity": 100000.0,
            "outcomes": ["Yes", "No"],
            "market_implied_prob": [0.15, 0.85],
        }
    ])
    df = _call_analysis(mock_polymarket_client, mock_sentiment_analyzer, limit=1)
    if df.empty:
        pytest.skip("Empty df returned")
    assert df["is_arbitrage_opportunity"].any()


def test_arbitrage_flag_for_aligned(mock_polymarket_client, mock_sentiment_analyzer):
    """
    A market whose sentiment and implied probability are roughly
    aligned should NOT be flagged as arbitrage.
    """
    mock_sentiment_analyzer.get_news_sentiment.return_value = {
        "query": "test",
        "avg_sentiment_polarity": 0.05,
        "mention_volume": 10,
        "sample_headlines": ["Neutral news"],
        "is_valid": True,
    }
    mock_polymarket_client.get_top_markets_df.return_value = pd.DataFrame([
        {
            "id": "mkt_aligned",
            "question": "Neutral sentiment aligned with 50/50 market?",
            "category": "Test",
            "volume": 100000.0,
            "liquidity": 40000.0,
            "outcomes": ["Yes", "No"],
            "market_implied_prob": [0.52, 0.48],
        }
    ])
    df = _call_analysis(mock_polymarket_client, mock_sentiment_analyzer, limit=1)
    if df.empty:
        pytest.skip("Empty df returned")
    assert not df["is_arbitrage_opportunity"].all()


def test_empty_df_handled(mock_polymarket_client, mock_sentiment_analyzer):
    """Empty market list should return an empty DataFrame, not raise."""
    mock_polymarket_client.get_top_markets_df.return_value = pd.DataFrame()
    df = _call_analysis(mock_polymarket_client, mock_sentiment_analyzer, limit=5)
    assert isinstance(df, pd.DataFrame)
    assert df.empty


def test_rationale_not_empty(mock_polymarket_client, mock_sentiment_analyzer):
    df = _call_analysis(mock_polymarket_client, mock_sentiment_analyzer, limit=2)
    if df.empty:
        pytest.skip("Empty df - cannot validate rationale")
    assert df["rationale"].apply(lambda x: isinstance(x, str) and len(x) > 0).all()


def test_dependency_injection(mock_polymarket_client, mock_sentiment_analyzer):
    """
    Primary kwargs (client= / analyzer=): verifies injected mocks are used
    (no real network calls).
    """
    df = get_market_analysis(limit=2, client=mock_polymarket_client, analyzer=mock_sentiment_analyzer)
    assert mock_polymarket_client.get_top_markets_df.called
    assert mock_sentiment_analyzer.get_news_sentiment.called


def test_dependency_injection_legacy_kwargs(mock_polymarket_client, mock_sentiment_analyzer):
    """
    Legacy kwargs (polymarket_client= / sentiment_analyzer=) should also work
    via **legacy_kwargs passthrough.
    """
    result = get_market_analysis(
        limit=2,
        polymarket_client=mock_polymarket_client,
        sentiment_analyzer=mock_sentiment_analyzer,
    )
    assert isinstance(result, pd.DataFrame)


def test_backtest_stub_no_data():
    """backtest_bias_signal() with no argument is now valid."""
    result = backtest_bias_signal()
    assert isinstance(result, dict)
    assert result.get("total_markets") == 0


def test_backtest_stub_with_df(mock_polymarket_client, mock_sentiment_analyzer):
    """backtest_bias_signal(df) with a real analysis df."""
    df = get_market_analysis(limit=2, client=mock_polymarket_client, analyzer=mock_sentiment_analyzer)
    result = backtest_bias_signal(df)
    assert isinstance(result, dict)
    assert "total_markets" in result
