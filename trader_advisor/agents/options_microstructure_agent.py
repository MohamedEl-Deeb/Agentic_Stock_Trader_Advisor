from __future__ import annotations


def run_options_microstructure_agent(iv_rank: float, flow_score: float) -> dict:
    anomaly = flow_score > 0.7
    implied_move_context = "elevated" if iv_rank > 0.7 else "normal"
    return {
        "flow_anomaly": anomaly,
        "implied_move_context": implied_move_context,
        "confidence": min(1.0, (iv_rank + flow_score) / 2),
    }
