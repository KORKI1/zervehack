"""Tests for ``pipeline.data_sources`` fetcher classes."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest

pd = pytest.importorskip("pandas")
data_sources = pytest.importorskip("pipeline.data_sources")


# ==========================================================================
# YFinanceClient
# ==========================================================================
class TestYFinanceClient:
    def test_default_sectors_list(self):
        client = data_sources.YFinanceClient()
        assert "XLE" in client.DEFAULT_SECTORS
        assert "ITA" in client.DEFAULT_SECTORS
        assert len(client.DEFAULT_SECTORS) >= 9

    def test_oil_tickers_cover_wti_and_brent(self):
        assert "CL=F" in data_sources.YFinanceClient.OIL_TICKERS
        assert "BZ=F" in data_sources.YFinanceClient.OIL_TICKERS

    def test_fetch_sector_returns_handles_empty(self, monkeypatch):
        """Empty yfinance response returns empty DataFrame, no raise."""
        import yfinance as yf

        monkeypatch.setattr(yf, "download", lambda *a, **k: pd.DataFrame())
        client = data_sources.YFinanceClient()
        df = client.fetch_sector_returns(
            tickers=["XLE"], start="2024-04-10", end="2024-04-15"
        )
        assert isinstance(df, pd.DataFrame)
        assert df.empty

    def test_fetch_sector_returns_happy_path(
        self, monkeypatch, mock_yfinance_response
    ):
        """Normal multi-ticker fetch returns a non-empty frame."""
        import yfinance as yf

        multi_df = pd.concat({"XLE": mock_yfinance_response}, axis=1)
        monkeypatch.setattr(yf, "download", lambda *a, **k: multi_df)
        client = data_sources.YFinanceClient()
        df = client.fetch_sector_returns(
            tickers=["XLE"], start="2024-04-10", end="2024-04-15"
        )
        assert not df.empty

    def test_fetch_sector_returns_network_error(self, monkeypatch):
        """``requests.RequestException`` from yfinance returns empty frame."""
        import requests

        import yfinance as yf

        def boom(*a, **k):
            raise requests.RequestException("DNS fail")

        monkeypatch.setattr(yf, "download", boom)
        client = data_sources.YFinanceClient()
        df = client.fetch_sector_returns(
            tickers=["XLE"], start="2024-04-10", end="2024-04-15"
        )
        assert df.empty

    def test_fetch_oil_prices_happy_path(self, monkeypatch, mock_yfinance_response):
        import yfinance as yf

        monkeypatch.setattr(yf, "download", lambda *a, **k: mock_yfinance_response)
        client = data_sources.YFinanceClient()
        df = client.fetch_oil_prices(start="2024-04-10", end="2024-04-15")
        assert not df.empty
        assert "Close" in df.columns

    def test_compute_daily_returns_flat(self, mock_yfinance_response):
        client = data_sources.YFinanceClient()
        returns = client.compute_daily_returns(mock_yfinance_response)
        assert not returns.empty
        # One row is dropped (first NaN), so we expect ``len-1`` rows.
        assert len(returns) == len(mock_yfinance_response) - 1

    def test_compute_daily_returns_empty_input(self):
        client = data_sources.YFinanceClient()
        out = client.compute_daily_returns(pd.DataFrame())
        assert out.empty


# ==========================================================================
# EIAClient
# ==========================================================================
class TestEIAClient:
    def test_init_with_env_var(self, monkeypatch):
        monkeypatch.setenv("EIA_API_KEY", "test_key_123")
        client = data_sources.EIAClient()
        assert client._api_key == "test_key_123"

    def test_init_with_explicit_key(self, monkeypatch):
        monkeypatch.delenv("EIA_API_KEY", raising=False)
        client = data_sources.EIAClient(api_key="explicit_key")
        assert client._api_key == "explicit_key"

    def test_missing_api_key_returns_empty(self, monkeypatch):
        monkeypatch.delenv("EIA_API_KEY", raising=False)
        client = data_sources.EIAClient()
        df = client.fetch_wti_spot_prices()
        assert df.empty

    def test_fetch_wti_spot_parses_response(self, monkeypatch, mock_eia_response):
        """Valid EIA response is parsed into a sorted DataFrame."""

        def fake_get(*args, **kwargs):
            resp = MagicMock()
            resp.status_code = 200
            resp.json.return_value = mock_eia_response
            resp.raise_for_status = lambda: None
            return resp

        client = data_sources.EIAClient(api_key="test")
        monkeypatch.setattr(client.session, "get", fake_get)
        df = client.fetch_wti_spot_prices()
        assert not df.empty
        assert "price_usd_per_bbl" in df.columns
        assert len(df) == 5
        # Verify ascending sort.
        assert df["date"].is_monotonic_increasing

    def test_fetch_brent_uses_brent_series(self, monkeypatch, mock_eia_response):
        captured = {}

        def fake_get(*args, **kwargs):
            captured["params"] = kwargs.get("params", {})
            resp = MagicMock()
            resp.status_code = 200
            resp.json.return_value = mock_eia_response
            resp.raise_for_status = lambda: None
            return resp

        client = data_sources.EIAClient(api_key="test")
        monkeypatch.setattr(client.session, "get", fake_get)
        client.fetch_brent_spot_prices()
        assert captured["params"]["facets[series][]"] == "RBRTE"

    def test_fetch_wti_handles_network_error(self, monkeypatch):
        """``requests.RequestException`` returns empty DataFrame."""
        import requests

        def fake_get(*args, **kwargs):
            raise requests.RequestException("network down")

        client = data_sources.EIAClient(api_key="test")
        monkeypatch.setattr(client.session, "get", fake_get)
        df = client.fetch_wti_spot_prices()
        assert df.empty

    def test_fetch_wti_handles_bad_payload(self, monkeypatch):
        def fake_get(*args, **kwargs):
            resp = MagicMock()
            resp.status_code = 200
            resp.json.return_value = {"unexpected": "shape"}
            resp.raise_for_status = lambda: None
            return resp

        client = data_sources.EIAClient(api_key="test")
        monkeypatch.setattr(client.session, "get", fake_get)
        df = client.fetch_wti_spot_prices()
        assert df.empty

    def test_timeout_is_passed(self, monkeypatch):
        """Verify a ``timeout`` kwarg of >=5s is always set on ``session.get``."""
        captured: dict = {}

        def fake_get(*args, **kwargs):
            captured.update(kwargs)
            resp = MagicMock()
            resp.status_code = 200
            resp.json.return_value = {"response": {"data": []}}
            resp.raise_for_status = lambda: None
            return resp

        client = data_sources.EIAClient(api_key="test")
        monkeypatch.setattr(client.session, "get", fake_get)
        client.fetch_wti_spot_prices()
        assert captured.get("timeout") is not None
        assert captured["timeout"] >= 5


# ==========================================================================
# NewsClient
# ==========================================================================
class TestNewsClient:
    def test_search_parses_rss(self, monkeypatch, sample_news_rss_xml):
        def fake_get(*args, **kwargs):
            resp = MagicMock()
            resp.status_code = 200
            resp.content = sample_news_rss_xml
            resp.raise_for_status = lambda: None
            return resp

        client = data_sources.NewsClient()
        monkeypatch.setattr(client.session, "get", fake_get)
        items = client.search("Iran attack")
        assert len(items) == 2
        assert items[0]["title"]
        assert "published" in items[0]
        assert items[0]["published"] is not None

    def test_search_handles_xml_error(self, monkeypatch):
        def fake_get(*args, **kwargs):
            resp = MagicMock()
            resp.status_code = 200
            resp.content = b"<<invalid xml"
            resp.raise_for_status = lambda: None
            return resp

        client = data_sources.NewsClient()
        monkeypatch.setattr(client.session, "get", fake_get)
        items = client.search("test query")
        assert items == []

    def test_search_handles_network_error(self, monkeypatch):
        import requests

        def boom(*args, **kwargs):
            raise requests.RequestException("timeout")

        client = data_sources.NewsClient()
        monkeypatch.setattr(client.session, "get", boom)
        items = client.search("q")
        assert items == []

    def test_search_event_window_keeps_in_range(
        self, monkeypatch, sample_news_rss_xml
    ):
        """Both sample items fall within ``+/- 1 day`` of 2024-04-13."""

        def fake_get(*args, **kwargs):
            resp = MagicMock()
            resp.status_code = 200
            resp.content = sample_news_rss_xml
            resp.raise_for_status = lambda: None
            return resp

        client = data_sources.NewsClient()
        monkeypatch.setattr(client.session, "get", fake_get)
        items = client.search_event_window(
            keywords=["Iran"],
            event_date="2024-04-13",
            window_days=1,
        )
        assert len(items) >= 1

    def test_search_event_window_rejects_bad_date(self):
        client = data_sources.NewsClient()
        out = client.search_event_window(
            keywords=["Iran"], event_date="not-a-date", window_days=1
        )
        assert out == []


# ==========================================================================
# HuggingFaceClient (Day 2 scaffold)
# ==========================================================================
class TestHuggingFaceClient:
    def test_list_candidate_datasets_nonempty(self):
        client = data_sources.HuggingFaceClient()
        datasets = client.list_candidate_datasets()
        assert isinstance(datasets, list)
        assert len(datasets) >= 1

    def test_list_candidate_datasets_returns_copy(self):
        """Mutating the returned list must not affect class state."""
        client = data_sources.HuggingFaceClient()
        datasets = client.list_candidate_datasets()
        datasets.append("mutated")
        assert "mutated" not in client.list_candidate_datasets()

    def test_load_dataset_sample_stub(self):
        """Day 2 stub returns an empty list without raising."""
        client = data_sources.HuggingFaceClient()
        result = client.load_dataset_sample("nonexistent/dataset")
        assert result == []
