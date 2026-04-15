from __future__ import annotations


def check_concentration(weight: float, max_weight: float = 0.1) -> bool:
    return weight <= max_weight


def check_liquidity(position_notional: float, adv: float, max_pct_adv: float = 0.05) -> bool:
    if adv <= 0:
        return False
    return (position_notional / adv) <= max_pct_adv
