from __future__ import annotations

from typing import Callable

from trader_advisor.config.runtime import RuntimeConfig


def bounded_synthesis(symbol: str, callback: Callable[[int], dict], config: RuntimeConfig) -> dict:
    last: dict = {}
    for round_id in range(1, config.max_requery_rounds + 1):
        last = callback(round_id)
        if not last.get("contradiction", False):
            return last
    last["warning"] = "Max re-query rounds reached"
    return last
