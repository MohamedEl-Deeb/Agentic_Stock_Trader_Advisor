from __future__ import annotations


def run_technical_quant_agent(momentum: float, volatility: float) -> dict:
    trend = "up" if momentum > 0.2 else "down" if momentum < -0.2 else "sideways"
    score = max(-1.0, min(1.0, momentum - (volatility * 0.05)))
    return {"trend": trend, "score": score, "momentum": momentum, "volatility": volatility}
