from __future__ import annotations

from trader_advisor.models.recommendation import Recommendation


def run_recommender(symbol: str, bias: float, drivers: list[str], invalidation: str) -> Recommendation:
    if bias > 0.35:
        action = "Buy"
    elif bias < -0.35:
        action = "Sell"
    elif abs(bias) < 0.1:
        action = "Wait"
    else:
        action = "Hold"
    rec = Recommendation(
        symbol=symbol,
        action=action,  # type: ignore[arg-type]
        confidence=min(0.95, max(0.05, abs(bias) + 0.4)),
        key_drivers=drivers,
        invalidation_condition=invalidation,
        alternatives=["Hedge with defined-risk options structure"],
    )
    rec.validate()
    return rec
