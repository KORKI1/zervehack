"""Shared pytest fixtures for Day 2 data pipeline tests."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# Make the ``geopolitical`` package importable as top-level ``pipeline``.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def mock_yfinance_response():
    """Minimal DataFrame resembling yfinance single-ticker output."""
    import numpy as np  # noqa: F401  (imported for downstream tests)
    import pandas as pd

    dates = pd.date_range("2024-04-10", periods=5, freq="D", tz="UTC")
    df = pd.DataFrame(
        {
            "Open": [45.0, 45.2, 45.1, 44.7, 44.9],
            "High": [45.5, 45.4, 45.3, 45.0, 45.1],
            "Low": [44.8, 44.9, 44.8, 44.5, 44.6],
            "Close": [45.2, 45.0, 44.9, 44.8, 45.0],
            "Volume": [10_000_000] * 5,
        },
        index=dates,
    )
    return df


@pytest.fixture
def mock_eia_response():
    """Minimal EIA API JSON response (RWTC)."""
    return {
        "response": {
            "total": 5,
            "data": [
                {"period": "2026-04-07", "value": "114.58", "series": "RWTC"},
                {"period": "2026-04-06", "value": "114.01", "series": "RWTC"},
                {"period": "2026-04-02", "value": "113.23", "series": "RWTC"},
                {"period": "2026-04-01", "value": "101.90", "series": "RWTC"},
                {"period": "2026-03-31", "value": "102.86", "series": "RWTC"},
            ],
        }
    }


@pytest.fixture
def mock_openai_classification_response():
    """Mock OpenAI chat completion for news classification."""
    mock = MagicMock()
    mock.choices = [MagicMock()]
    mock.choices[0].message.content = (
        '{"is_geopolitical": true, "severity": "high", '
        '"expected_oil_impact_pct": 4.5, '
        '"affected_sectors": ["energy", "defense"], '
        '"confidence": 0.85, '
        '"rationale": "Direct military action triggers oil risk premium."}'
    )
    mock.usage = MagicMock()
    mock.usage.prompt_tokens = 120
    mock.usage.completion_tokens = 50
    return mock


@pytest.fixture
def mock_openai_narrative_response():
    """Mock OpenAI chat completion for narrative generation."""
    mock = MagicMock()
    mock.choices = [MagicMock()]
    mock.choices[0].message.content = (
        "On April 13, 2024, Iran launched its first direct drone and missile "
        "attack on Israeli territory. Markets reacted cautiously on Monday's "
        "open: SPY fell 1.25%, a clear risk-off signal, while defense ETF "
        "ITA held flat as investors already priced in the escalation.\n\n"
        "The oil market told a more nuanced story. WTI crude actually dipped "
        "0.94%, suggesting demand concerns outweighed supply risk -- a "
        "pattern that echoes 2020's COVID-era oil paradox."
    )
    mock.usage = MagicMock()
    mock.usage.prompt_tokens = 150
    mock.usage.completion_tokens = 180
    return mock


@pytest.fixture
def sample_news_rss_xml():
    """Sample Google News RSS response used by NewsClient tests."""
    return (
        b'<?xml version="1.0"?>\n'
        b'<rss version="2.0">\n'
        b"<channel>\n"
        b"<title>Google News</title>\n"
        b"<item>\n"
        b"  <title>Iran launches drone attack on Israel - Reuters</title>\n"
        b"  <link>https://example.com/iran-attack</link>\n"
        b"  <pubDate>Sat, 13 Apr 2024 20:00:00 GMT</pubDate>\n"
        b"  <source>Reuters</source>\n"
        b"</item>\n"
        b"<item>\n"
        b"  <title>Oil prices surge 3% on Middle East tensions - Bloomberg</title>\n"
        b"  <link>https://example.com/oil-surge</link>\n"
        b"  <pubDate>Sun, 14 Apr 2024 08:30:00 GMT</pubDate>\n"
        b"  <source>Bloomberg</source>\n"
        b"</item>\n"
        b"</channel>\n"
        b"</rss>\n"
    )
