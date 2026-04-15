from __future__ import annotations

from datetime import datetime, timedelta


def is_stale(ts: datetime | None, max_age_seconds: int, now: datetime | None = None) -> bool:
    if ts is None:
        return True
    now = now or datetime.utcnow()
    return now - ts > timedelta(seconds=max_age_seconds)
