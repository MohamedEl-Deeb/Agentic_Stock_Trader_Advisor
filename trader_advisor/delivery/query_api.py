from __future__ import annotations

from trader_advisor.models.recommendation import Recommendation


def render_query_response(user_query: str, answer_summary: str, rec: Recommendation, caveats: list[str]) -> dict:
    return {
        "query": user_query,
        "answer": answer_summary,
        "key_drivers": rec.key_drivers,
        "suggested_action": rec.action,
        "confidence": rec.confidence,
        "invalidation_condition": rec.invalidation_condition,
        "caveats": caveats,
        "as_of": rec.as_of.isoformat(),
    }
