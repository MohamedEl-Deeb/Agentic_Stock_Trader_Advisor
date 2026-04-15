from __future__ import annotations

from trader_advisor.config.runtime import RuntimeConfig


def choose_pipeline_path(user_query: str, config: RuntimeConfig) -> str:
    if user_query == config.full_refresh_phrase:
        return "full_recompute"
    return "incremental"
