from __future__ import annotations


def run_daily_scanner_agent(candidates: list[dict], remaining_slots: int) -> list[dict]:
    ordered = sorted(candidates, key=lambda c: c.get("priority", 0), reverse=True)
    return ordered[: max(0, min(2, remaining_slots))]
