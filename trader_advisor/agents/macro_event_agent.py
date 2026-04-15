from __future__ import annotations


def run_macro_event_agent(events: list[dict]) -> dict:
    ranked = sorted(events, key=lambda x: x.get("impact", 0), reverse=True)
    return {
        "ranked_events": ranked,
        "impact_hypotheses": [e.get("hypothesis", "unknown") for e in ranked],
        "confidence": 0.6 if ranked else 0.2,
    }
