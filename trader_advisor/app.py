from __future__ import annotations

from trader_advisor.agents.recommender_portfolio_agent import run_recommender
from trader_advisor.config.runtime import RuntimeConfig
from trader_advisor.orchestration.pipeline import choose_pipeline_path


def handle_query(user_query: str, symbol: str = "SPY") -> dict:
    config = RuntimeConfig.load()
    path = choose_pipeline_path(user_query, config)
    rec = run_recommender(
        symbol=symbol,
        bias=0.2 if path == "incremental" else 0.3,
        drivers=["multi-agent synthesis", "risk gate status"],
        invalidation="Thesis invalid if support breaks on high volume",
    )
    return {
        "mode": path,
        "recommendation": rec,
    }
