from __future__ import annotations


def price_invalidation(entry: float, current: float, threshold_pct: float = 0.08) -> bool:
    if entry <= 0:
        return True
    return abs(current - entry) / entry >= threshold_pct
