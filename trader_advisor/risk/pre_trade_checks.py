from __future__ import annotations

from trader_advisor.risk.constraints_engine import check_liquidity


def run_pre_trade_checks(position_notional: float, adv: float) -> dict:
    liquidity_ok = check_liquidity(position_notional, adv)
    return {"liquidity_ok": liquidity_ok, "slippage_bucket": "low" if liquidity_ok else "high"}
