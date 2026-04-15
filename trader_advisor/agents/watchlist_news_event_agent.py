from __future__ import annotations


def run_watchlist_news_event_agent(watchlist: list[str], news: list[dict]) -> dict:
    flags = [n for n in news if n.get("symbol") in watchlist]
    return {"event_flags": flags, "unresolved_catalysts": [f for f in flags if not f.get("resolved")]}
