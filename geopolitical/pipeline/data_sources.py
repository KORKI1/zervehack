"""
Data source fetchers for the ZerveHack v2 geopolitical event study pipeline.

This module hosts four thin, typed, well-logged client classes:

- :class:`YFinanceClient` -- sector ETFs + crude oil futures via ``yfinance``.
- :class:`EIAClient` -- daily spot prices from the US Energy Information
  Administration REST API v2.
- :class:`NewsClient` -- Google News RSS scraping with ``defusedxml``.
- :class:`HuggingFaceClient` -- scaffold only for Day 2; real dataset
  loading is planned for Day 5.

Design principles
-----------------
1. Network failures are *logged* and degrade to an empty result
   (``pd.DataFrame()`` / ``[]``) rather than propagating exceptions -- the
   pipeline upstream should never crash because a single fetcher returned
   nothing.
2. Only narrow, specific exceptions are caught
   (``requests.RequestException``, ``ValueError``, ``KeyError``,
   ``json.JSONDecodeError``, ``ET.ParseError``). Anything else bubbles up
   so we can spot bugs during development.
3. No ``print`` -- everything goes through ``logging.getLogger(__name__)``.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Any
from urllib.parse import quote_plus

import pandas as pd
import requests
from defusedxml import ElementTree as ET

logger = logging.getLogger(__name__)


# =====================================================================
# YFinanceClient
# =====================================================================
class YFinanceClient:
    """
    Fetch sector ETFs and crude oil futures from Yahoo Finance.

    The client monitors the nine SPDR sector ETFs plus three specialty
    funds that are most sensitive to geopolitical shocks:

    - XLE (Energy), XLF (Financials), XLK (Tech), XLV (Health),
      XLY (Cons Disc), XLP (Cons Staples), XLI (Industrials),
      XLB (Materials), XLU (Utilities)
    - IYT (Transports), ITA (Defense), XOP (Oil & Gas Exploration)
    - Crude oil futures: ``CL=F`` (WTI) and ``BZ=F`` (Brent)
    """

    DEFAULT_SECTORS: list[str] = [
        "XLE",
        "XLF",
        "XLK",
        "XLV",
        "XLY",
        "XLP",
        "XLI",
        "XLB",
        "XLU",
        "IYT",
        "ITA",
        "XOP",
    ]
    OIL_TICKERS: list[str] = ["CL=F", "BZ=F"]  # WTI, Brent futures

    def fetch_sector_returns(
        self,
        start: str,
        end: str,
        tickers: list[str] | None = None,
        interval: str = "1d",
    ) -> pd.DataFrame:
        """
        Download OHLCV bars for a basket of tickers.

        Parameters
        ----------
        start, end : str
            ``YYYY-MM-DD`` window bounds (``end`` is exclusive, following
            yfinance convention).
        tickers : list[str] | None
            Symbols to download; defaults to :attr:`DEFAULT_SECTORS`.
        interval : str
            yfinance interval string (``"1d"``, ``"1h"``, ...).

        Returns
        -------
        pandas.DataFrame
            MultiIndex columns ``(ticker, field)`` where ``field`` is one
            of ``Open, High, Low, Close, Volume``. Empty DataFrame on
            failure (no raise).
        """
        symbols = tickers if tickers else self.DEFAULT_SECTORS
        try:
            import yfinance as yf  # lazy import keeps unit tests fast

            df = yf.download(
                tickers=symbols,
                start=start,
                end=end,
                interval=interval,
                group_by="ticker",
                progress=False,
                auto_adjust=False,
                threads=True,
            )
        except (requests.RequestException, ValueError, KeyError) as exc:
            logger.warning(
                "YFinanceClient.fetch_sector_returns failed for %s: %s",
                symbols,
                exc,
            )
            return pd.DataFrame()

        if df is None or df.empty:
            logger.info(
                "YFinanceClient.fetch_sector_returns returned no rows for %s",
                symbols,
            )
            return pd.DataFrame()

        # Ensure a timezone-aware UTC DatetimeIndex so downstream event
        # study code can align on UTC event times consistently.
        if isinstance(df.index, pd.DatetimeIndex):
            if df.index.tz is None:
                df.index = df.index.tz_localize("UTC")
            else:
                df.index = df.index.tz_convert("UTC")
        return df

    def fetch_oil_prices(
        self,
        start: str,
        end: str,
        ticker: str = "CL=F",
        interval: str = "1d",
    ) -> pd.DataFrame:
        """
        Fetch WTI (``CL=F``) or Brent (``BZ=F``) futures OHLCV bars.

        Parameters
        ----------
        start, end : str
            ``YYYY-MM-DD`` window bounds.
        ticker : str
            Yahoo Finance futures symbol. Defaults to WTI ``CL=F``.
        interval : str
            yfinance interval string.

        Returns
        -------
        pandas.DataFrame
            Single-ticker OHLCV frame. Empty DataFrame on failure.
        """
        try:
            import yfinance as yf

            df = yf.download(
                tickers=ticker,
                start=start,
                end=end,
                interval=interval,
                progress=False,
                auto_adjust=False,
                threads=False,
            )
        except (requests.RequestException, ValueError, KeyError) as exc:
            logger.warning(
                "YFinanceClient.fetch_oil_prices failed for %s: %s", ticker, exc
            )
            return pd.DataFrame()

        if df is None or df.empty:
            logger.info("YFinanceClient.fetch_oil_prices: no rows for %s", ticker)
            return pd.DataFrame()

        if isinstance(df.index, pd.DatetimeIndex):
            if df.index.tz is None:
                df.index = df.index.tz_localize("UTC")
            else:
                df.index = df.index.tz_convert("UTC")
        return df

    def compute_daily_returns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compute log returns from a price frame.

        Handles both flat (single-ticker) and MultiIndex (multi-ticker)
        column layouts transparently.

        Parameters
        ----------
        df : pandas.DataFrame
            Output of :meth:`fetch_sector_returns` or
            :meth:`fetch_oil_prices`. Must contain a ``Close`` column
            (possibly nested inside a MultiIndex).

        Returns
        -------
        pandas.DataFrame
            Log-return series with the same index as ``df``. First row
            will be NaN (and is dropped).
        """
        if df is None or df.empty:
            return pd.DataFrame()

        import numpy as np

        # Select Close column(s). MultiIndex case vs flat case.
        if isinstance(df.columns, pd.MultiIndex):
            try:
                close = df.xs("Close", axis=1, level=-1)
            except KeyError:
                logger.warning(
                    "compute_daily_returns: no 'Close' field in MultiIndex columns"
                )
                return pd.DataFrame()
        else:
            if "Close" not in df.columns:
                logger.warning("compute_daily_returns: no 'Close' column")
                return pd.DataFrame()
            close = df[["Close"]]

        log_returns = np.log(close / close.shift(1))
        return log_returns.dropna(how="all")


# =====================================================================
# EIAClient
# =====================================================================
class EIAClient:
    """
    Thin client for the US Energy Information Administration REST API v2.

    Free tier allows 5000 requests/hour, which is more than enough for
    daily batch refreshes. Docs: https://www.eia.gov/opendata/documentation.php
    """

    BASE_URL: str = "https://api.eia.gov/v2"
    SPOT_PATH: str = "/petroleum/pri/spt/data/"
    NG_PATH: str = "/natural-gas/pri/fut/data/"  # kept for possible future use

    # Each series id is unique to the endpoint.
    SERIES_WTI: str = "RWTC"
    SERIES_BRENT: str = "RBRTE"
    SERIES_HENRY_HUB: str = "RNGWHHD"

    def __init__(self, api_key: str | None = None) -> None:
        """
        Parameters
        ----------
        api_key : str | None
            If not provided, falls back to ``EIA_API_KEY`` environment
            variable. The client still constructs cleanly with a missing
            key -- requests will simply fail at call time.
        """
        self._api_key: str | None = api_key or os.getenv("EIA_API_KEY")
        self.session: requests.Session = requests.Session()
        self.session.headers.update({"User-Agent": "ZerveHack-v2/1.0"})

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------
    def _fetch_spot_series(
        self,
        series_id: str,
        start: str | None,
        end: str | None,
        limit: int,
        endpoint_path: str = SPOT_PATH,
    ) -> pd.DataFrame:
        """Shared implementation for WTI/Brent/NG spot series fetches."""
        if not self._api_key:
            logger.warning(
                "EIAClient._fetch_spot_series: missing API key for series %s",
                series_id,
            )
            return pd.DataFrame()

        url = f"{self.BASE_URL}{endpoint_path}"
        params: dict[str, Any] = {
            "api_key": self._api_key,
            "frequency": "daily",
            "data[0]": "value",
            "facets[series][]": series_id,
            "sort[0][column]": "period",
            "sort[0][direction]": "desc",
            "length": limit,
        }
        if start:
            params["start"] = start
        if end:
            params["end"] = end

        try:
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            payload = resp.json()
        except requests.RequestException as exc:
            logger.warning(
                "EIAClient: network error fetching series %s: %s", series_id, exc
            )
            return pd.DataFrame()
        except (json.JSONDecodeError, ValueError) as exc:
            logger.warning(
                "EIAClient: invalid JSON for series %s: %s", series_id, exc
            )
            return pd.DataFrame()

        try:
            rows = payload["response"]["data"]
        except (KeyError, TypeError) as exc:
            logger.warning(
                "EIAClient: unexpected response shape for %s: %s",
                series_id,
                exc,
            )
            return pd.DataFrame()

        if not rows:
            return pd.DataFrame(columns=["date", "price_usd_per_bbl"])

        df = pd.DataFrame(rows)
        # EIA returns 'period' (YYYY-MM-DD) and 'value' as string.
        if "period" not in df.columns or "value" not in df.columns:
            logger.warning(
                "EIAClient: missing expected columns, got %s", list(df.columns)
            )
            return pd.DataFrame()

        df["date"] = pd.to_datetime(df["period"], errors="coerce")
        df["price_usd_per_bbl"] = pd.to_numeric(df["value"], errors="coerce")
        df = df.dropna(subset=["date", "price_usd_per_bbl"])
        df = df.sort_values("date").reset_index(drop=True)
        return df[["date", "price_usd_per_bbl"]]

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------
    def fetch_wti_spot_prices(
        self,
        start: str | None = None,
        end: str | None = None,
        limit: int = 500,
    ) -> pd.DataFrame:
        """
        Fetch WTI (Cushing, OK) daily spot prices, series ``RWTC``.

        Parameters
        ----------
        start, end : str | None
            Optional ``YYYY-MM-DD`` bounds. When ``None`` the API returns
            the most recent ``limit`` observations.
        limit : int
            Max rows to fetch (EIA ``length`` parameter).

        Returns
        -------
        pandas.DataFrame
            Columns: ``[date, price_usd_per_bbl]`` sorted ascending by
            date. Empty DataFrame on failure.
        """
        return self._fetch_spot_series(self.SERIES_WTI, start, end, limit)

    def fetch_brent_spot_prices(
        self,
        start: str | None = None,
        end: str | None = None,
        limit: int = 500,
    ) -> pd.DataFrame:
        """Fetch Brent (Europe) daily spot prices, series ``RBRTE``."""
        return self._fetch_spot_series(self.SERIES_BRENT, start, end, limit)

    def fetch_natural_gas_spot(
        self,
        start: str | None = None,
        end: str | None = None,
        limit: int = 500,
    ) -> pd.DataFrame:
        """
        Fetch Henry Hub natural gas daily spot prices, series ``RNGWHHD``.

        Notes
        -----
        The natural gas series lives under a different EIA endpoint in
        API v2. We still use the petroleum spot path here because the
        RNGWHHD series is exposed through the unified spot feed for the
        subset of queries we need on Day 2. Full natural-gas tree support
        is a Day 6+ task.
        """
        return self._fetch_spot_series(self.SERIES_HENRY_HUB, start, end, limit)


# =====================================================================
# NewsClient
# =====================================================================
class NewsClient:
    """
    Fetch news headlines via the (unofficial) Google News RSS endpoint.

    Uses ``defusedxml`` to parse the RSS response safely. Google News RSS
    has no date filter query parameter, so date-window search is
    performed client-side by filtering on ``pubDate``.
    """

    BASE_URL: str = "https://news.google.com/rss/search"

    def __init__(self) -> None:
        self.session: requests.Session = requests.Session()
        self.session.headers.update({"User-Agent": "ZerveHack-v2/1.0"})

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _parse_pub_date(raw: str | None) -> datetime | None:
        """Parse RFC-2822 ``pubDate`` into a UTC-aware ``datetime``."""
        if not raw:
            return None
        try:
            dt = parsedate_to_datetime(raw)
        except (TypeError, ValueError):
            return None
        if dt is None:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)

    @staticmethod
    def _parse_rss_items(content: bytes) -> list[dict[str, Any]]:
        """Parse an RSS payload into a list of item dicts."""
        try:
            root = ET.fromstring(content)
        except ET.ParseError as exc:
            logger.warning("NewsClient: XML parse error: %s", exc)
            return []

        items: list[dict[str, Any]] = []
        for item in root.iter("item"):
            title_el = item.find("title")
            link_el = item.find("link")
            pub_el = item.find("pubDate")
            source_el = item.find("source")

            title = title_el.text if title_el is not None else ""
            link = link_el.text if link_el is not None else ""
            published = NewsClient._parse_pub_date(
                pub_el.text if pub_el is not None else None
            )
            source = ""
            if source_el is not None:
                source = source_el.text or source_el.attrib.get("url", "") or ""

            items.append(
                {
                    "title": title or "",
                    "link": link or "",
                    "published": published,
                    "source": source,
                }
            )
        return items

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------
    def search(
        self,
        query: str,
        limit: int = 20,
        lang: str = "en-US",
        country: str = "US",
    ) -> list[dict[str, Any]]:
        """
        Search Google News RSS for a free-text query.

        Parameters
        ----------
        query : str
            Search string.
        limit : int
            Maximum number of items to return (applied post-parse).
        lang : str
            Google News ``hl`` parameter (e.g. ``"en-US"``).
        country : str
            Google News ``gl`` parameter (e.g. ``"US"``).

        Returns
        -------
        list[dict]
            Each dict has ``title``, ``link``, ``published`` (datetime or
            None), ``source``. Empty list on failure.
        """
        lang_short = lang.split("-", 1)[0]
        url = (
            f"{self.BASE_URL}?q={quote_plus(query)}"
            f"&hl={lang}&gl={country}&ceid={country}:{lang_short}"
        )
        try:
            resp = self.session.get(url, timeout=10)
            resp.raise_for_status()
            content = resp.content
        except requests.RequestException as exc:
            logger.warning("NewsClient.search network error: %s", exc)
            return []

        items = self._parse_rss_items(content)
        return items[:limit]

    def search_event_window(
        self,
        keywords: list[str],
        event_date: str,
        window_days: int = 3,
        lang: str = "en-US",
        country: str = "US",
    ) -> list[dict[str, Any]]:
        """
        Search within a ``+/- window_days`` window around ``event_date``.

        Parameters
        ----------
        keywords : list[str]
            Terms to OR-join into the search query.
        event_date : str
            ``YYYY-MM-DD`` event anchor.
        window_days : int
            Half-width of the filtering window in days.
        lang, country : str
            Passed through to :meth:`search`.

        Returns
        -------
        list[dict]
            Items whose ``published`` falls inside the window. Items with
            missing ``published`` are kept (we can't filter them safely).
        """
        try:
            anchor = datetime.strptime(event_date, "%Y-%m-%d").replace(
                tzinfo=timezone.utc
            )
        except ValueError as exc:
            logger.warning(
                "NewsClient.search_event_window: bad event_date %r: %s",
                event_date,
                exc,
            )
            return []

        lo = anchor - timedelta(days=window_days)
        hi = anchor + timedelta(days=window_days + 1)  # inclusive end day

        query = " OR ".join(keywords) if keywords else ""
        all_items = self.search(query, limit=100, lang=lang, country=country)

        filtered: list[dict[str, Any]] = []
        for item in all_items:
            pub = item.get("published")
            if pub is None:
                filtered.append(item)
                continue
            if lo <= pub <= hi:
                filtered.append(item)
        return filtered


# =====================================================================
# HuggingFaceClient (Day 2 scaffold)
# =====================================================================
class HuggingFaceClient:
    """
    Loader scaffold for HuggingFace news sentiment datasets.

    Day 2 intentionally ships a stub: dataset research is ongoing and the
    real ``datasets.load_dataset`` wiring lands in Day 5 together with
    the event-detection pipeline. The only live method today is
    :meth:`list_candidate_datasets`, which returns the current shortlist.
    """

    CANDIDATES: list[str] = [
        "cardiffnlp/tweet_eval",
        "SetFit/tweet_sentiment_extraction",
        # TODO Day 5: add geopolitical-specific datasets (GDELT, FinancialPhraseBank).
    ]

    def list_candidate_datasets(self) -> list[str]:
        """Return the current shortlist of candidate dataset IDs."""
        return list(self.CANDIDATES)

    def load_dataset_sample(
        self, dataset_id: str, n: int = 10
    ) -> list[dict[str, Any]]:
        """
        Day 2 stub: always returns an empty list without raising.

        The Day 5 implementation will use ``datasets.load_dataset`` with
        streaming + a ``take(n)`` shortcut so we can sample without
        pulling the whole corpus.
        """
        logger.info(
            "HuggingFaceClient.load_dataset_sample is a Day 2 stub "
            "(dataset_id=%s, n=%d); full implementation in Day 5",
            dataset_id,
            n,
        )
        return []
