from __future__ import annotations

from trader_advisor.config.runtime import RuntimeConfig


def run_execution_readiness(config: RuntimeConfig, liquidity_ok: bool, risk_ok: bool) -> dict:
    if not config.ibkr_enable_trading:
        return {"go_no_go": "no-go", "reason": "Trading disabled by policy"}
    if not liquidity_ok:
        return {"go_no_go": "no-go", "reason": "Liquidity check failed"}
    if not risk_ok:
        return {"go_no_go": "no-go", "reason": "Risk checks failed"}
    return {"go_no_go": "go", "reason": "All checks passed"}
