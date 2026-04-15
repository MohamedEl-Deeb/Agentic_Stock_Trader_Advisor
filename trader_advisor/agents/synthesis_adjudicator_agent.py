from __future__ import annotations


def run_synthesis(inputs: dict) -> dict:
    contradictions = []
    if inputs.get("fundamental", 0) > 0 and inputs.get("technical", 0) < 0:
        contradictions.append("fundamental_vs_technical")
    bias = sum([inputs.get("macro", 0), inputs.get("fundamental", 0), inputs.get("technical", 0), inputs.get("options", 0)])
    return {
        "contradiction": bool(contradictions),
        "contradictions": contradictions,
        "bias": max(-1.0, min(1.0, bias / 4)),
        "confidence": 0.55 if contradictions else 0.72,
    }
