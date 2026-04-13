from __future__ import annotations

import json
import logging
import requests
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class PolymarketClient:
    """Read-only client for Polymarket Gamma API"""
    BASE_URL = "https://gamma-api.polymarket.com"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "ZerveHack/1.0 (hackathon)"})
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def get_events(self, limit: int = 20, active: bool = True) -> List[Dict[str, Any]]:
        """Fetch active events on Polymarket"""
        params = {
            "limit": limit,
            "active": "true" if active else "false",
            "closed": "false"
        }
        try:
            response = self.session.get(f"{self.BASE_URL}/events", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error("Failed to fetch events: %s", e)
            return []

    def get_top_markets_df(self, limit: int = 20) -> pd.DataFrame:
        """Fetch top active markets and return as a pandas DataFrame"""
        params = {
            "limit": limit,
            "active": "true",
            "closed": "false",
            "order": "volumeNum",
            "ascending": "false"
        }
        try:
            response = self.session.get(f"{self.BASE_URL}/markets", params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as e:
            logger.error("Failed to fetch markets: %s", e)
            return pd.DataFrame()

        markets = []
        for market in data:
            if not market.get("active", False):
                continue

            raw_prices = market.get("outcomePrices", "[]")
            try:
                market_implied_prob: list[float] = [float(p) for p in json.loads(raw_prices)]
            except (json.JSONDecodeError, ValueError, TypeError):
                logger.warning("Failed to parse outcomePrices for market %s", market.get("conditionId"))
                market_implied_prob = []

            raw_outcomes = market.get("outcomes", "[]")
            try:
                outcomes: list[str] = [str(o) for o in json.loads(raw_outcomes)]
            except (json.JSONDecodeError, ValueError, TypeError):
                logger.warning("Failed to parse outcomes for market %s", market.get("conditionId"))
                outcomes = []

            markets.append({
                "id": market.get("conditionId"),
                "question": market.get("question"),
                "category": market.get("category"),
                "volume": float(market.get("volumeNum", 0.0)),
                "liquidity": float(market.get("liquidityNum", 0.0)),
                "outcomes": outcomes,
                "market_implied_prob": market_implied_prob,
            })

        return pd.DataFrame(markets)

    def get_resolved_markets_df(self, limit: int = 100) -> pd.DataFrame:
        """
        Fetch recently-resolved markets for backtesting.

        Polymarket's Gamma API exposes closed/resolved markets via the
        same /markets endpoint with ``closed=true``. The resolution
        outcome is indicated by the ``winnerOutcome`` or inferred from
        the final ``outcomePrices`` (winning side = 1.0).

        Parameters
        ----------
        limit : int
            Max number of resolved markets to fetch.

        Returns
        -------
        pd.DataFrame
            Columns: id, question, category, volume, market_implied_prob,
            resolved_outcome (0 or 1, or None if unparseable), resolved_yes (bool)
        """
        params = {
            "limit": limit,
            "active": "false",
            "closed": "true",
            "order": "volumeNum",
            "ascending": "false",
        }
        try:
            response = self.session.get(
                f"{self.BASE_URL}/markets",
                params=params,
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            logger.warning("Failed to fetch resolved markets: %s", exc)
            return pd.DataFrame()

        rows = []
        for market in data:
            if market.get("active", False):
                continue  # skip still-active
            try:
                raw_prices = market.get("outcomePrices", "[]")
                if isinstance(raw_prices, str):
                    prices = [float(p) for p in json.loads(raw_prices)]
                else:
                    prices = [float(p) for p in raw_prices]
            except (json.JSONDecodeError, ValueError, TypeError):
                prices = []

            # Determine resolved outcome: winning side typically has price 1.0
            resolved_yes = None
            if len(prices) >= 2:
                if prices[0] >= 0.99:
                    resolved_yes = True
                elif prices[1] >= 0.99:
                    resolved_yes = False

            rows.append({
                "id": market.get("conditionId") or market.get("id"),
                "question": market.get("question"),
                "category": market.get("category"),
                "volume": float(market.get("volumeNum", 0.0) or 0.0),
                "market_implied_prob": prices,
                "resolved_outcome": int(resolved_yes) if resolved_yes is not None else None,
                "resolved_yes": resolved_yes,
            })

        df = pd.DataFrame(rows)
        return df

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    client = PolymarketClient()
    logger.info("Fetching top Polymarket active markets...")
    df = client.get_top_markets_df(limit=3)
    if df.empty:
        logger.warning("No data returned.")
    else:
        print(df[['question', 'volume', 'market_implied_prob']])

    print("\nFetching resolved markets sample...")
    resolved = client.get_resolved_markets_df(limit=5)
    print(f"Got {len(resolved)} resolved markets")
    if not resolved.empty:
        print(resolved[["question", "resolved_yes"]].head())
