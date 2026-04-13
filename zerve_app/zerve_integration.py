"""
Zerve Integration Layer
=======================
This module provides Zerve-notebook-friendly entry points for the
Bias & Arbitrage Detector. Each function is designed to be called
from a single Zerve notebook cell and returns JSON-serializable data
suitable for Zerve's API Deployment feature.

Usage in a Zerve notebook cell:
    from zerve_app.zerve_integration import zerve_run_analysis
    result = zerve_run_analysis(limit=10)

To deploy as a Zerve API endpoint, wrap `zerve_run_analysis` in
Zerve's deployment workflow - the function signature is already
JSON-compatible (primitive types only).
"""
from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

# Optional Zerve environment detection
ZERVE_PROJECT_ID = os.getenv("ZERVE_PROJECT_ID")
ZERVE_API_KEY = os.getenv("ZERVE_API_KEY")
IS_ZERVE_RUNTIME = bool(ZERVE_PROJECT_ID)


@dataclass
class BiasReport:
    """JSON-serializable report returned by the Zerve API endpoint."""
    generated_at: str
    markets_scanned: int
    arbitrage_count: int
    top_opportunity: dict[str, Any] | None
    mean_bias_score: float
    max_calibration_gap: float
    zerve_project_id: str | None

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, ensure_ascii=False)


def zerve_run_analysis(limit: int = 10) -> dict[str, Any]:
    """
    Main Zerve notebook entry point.

    Designed for a single-cell call in a Zerve notebook. Returns a
    dict ready for Zerve API Deployment. Can be directly wrapped as
    a REST endpoint via Zerve's deployment feature.

    Parameters
    ----------
    limit : int
        Number of top markets to analyze (default 10).

    Returns
    -------
    dict
        JSON-serializable analysis report.
    """
    from zerve_app.bias_modeling import get_market_analysis

    logger.info("[Zerve] Starting bias analysis (limit=%d)", limit)
    df = get_market_analysis(limit=limit)

    if df.empty:
        report = BiasReport(
            generated_at=datetime.now(timezone.utc).isoformat(),
            markets_scanned=0,
            arbitrage_count=0,
            top_opportunity=None,
            mean_bias_score=0.0,
            max_calibration_gap=0.0,
            zerve_project_id=ZERVE_PROJECT_ID,
        )
        return asdict(report)

    arbitrage_df = df[df["is_arbitrage_opportunity"]]
    top = arbitrage_df.iloc[0] if not arbitrage_df.empty else None

    top_dict = None
    if top is not None:
        top_dict = {
            "question": str(top["question"]),
            "yes_prob": float(top.get("yes_prob", 0.0)),
            "sentiment_polarity": float(top["sentiment_polarity"]),
            "bias_score": float(top["bias_score"]),
            "calibration_gap": float(top["calibration_gap"]),
            "rationale": str(top.get("rationale", "")),
        }

    report = BiasReport(
        generated_at=datetime.now(timezone.utc).isoformat(),
        markets_scanned=int(len(df)),
        arbitrage_count=int(len(arbitrage_df)),
        top_opportunity=top_dict,
        mean_bias_score=float(df["bias_score"].mean()),
        max_calibration_gap=float(df["calibration_gap"].max()),
        zerve_project_id=ZERVE_PROJECT_ID,
    )

    logger.info(
        "[Zerve] Analysis complete: %d arbitrage opportunities found",
        report.arbitrage_count,
    )
    return asdict(report)


def zerve_export_csv(limit: int = 20, path: str = "/tmp/zerve_bias_report.csv") -> str:
    """
    Export a full analysis to CSV. Designed for Zerve's file-output
    cells where downstream notebooks consume the data.
    """
    from zerve_app.bias_modeling import get_market_analysis

    df = get_market_analysis(limit=limit)
    df.to_csv(path, index=False)
    logger.info("[Zerve] Exported %d rows to %s", len(df), path)
    return path


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    result = zerve_run_analysis(limit=5)
    print(json.dumps(result, indent=2, ensure_ascii=False))
