from __future__ import annotations


def run_fundamental_agent(metrics: dict[str, float]) -> dict:
    score = 0.0
    score += 0.4 if metrics.get("rev_growth", 0) > 0.1 else -0.2
    score += 0.3 if metrics.get("margin_trend", 0) > 0 else -0.2
    score += 0.3 if metrics.get("valuation_z", 0) < 1 else -0.2
    score = max(-1.0, min(1.0, score))
    return {"score": score, "signals": metrics}
