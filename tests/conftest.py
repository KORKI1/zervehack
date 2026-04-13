"""Shared pytest fixtures."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pandas as pd
import pytest

# Add project root so imports work without install
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def fake_markets_df():
    return pd.DataFrame([
        {
            "id": "mkt_1",
            "question": "Will the Fed cut rates in May 2026?",
            "category": "Economics",
            "volume": 150000.0,
            "liquidity": 50000.0,
            "outcomes": ["Yes", "No"],
            "market_implied_prob": [0.72, 0.28],
        },
        {
            "id": "mkt_2",
            "question": "Will Bitcoin hit $200k in 2026?",
            "category": "Crypto",
            "volume": 80000.0,
            "liquidity": 30000.0,
            "outcomes": ["Yes", "No"],
            "market_implied_prob": [0.15, 0.85],
        },
    ])


@pytest.fixture
def fake_sentiment():
    return {
        "query": "test",
        "avg_sentiment_polarity": 0.35,
        "mention_volume": 12,
        "sample_headlines": ["Headline 1", "Headline 2"],
        "is_valid": True,
    }


@pytest.fixture
def mock_polymarket_client(fake_markets_df):
    client = MagicMock()
    client.get_top_markets_df.return_value = fake_markets_df
    return client


@pytest.fixture
def mock_sentiment_analyzer(fake_sentiment):
    analyzer = MagicMock()
    analyzer.get_news_sentiment.return_value = fake_sentiment
    return analyzer
