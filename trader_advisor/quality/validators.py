from __future__ import annotations

from trader_advisor.models.snapshots import PositionSnapshot
from trader_advisor.quality.flags import MISSING_CON_ID, STALE_QUOTE
from trader_advisor.quality.freshness import is_stale


def validate_position(snapshot: PositionSnapshot) -> list[str]:
    flags: list[str] = []
    if snapshot.con_id is None:
        flags.append(MISSING_CON_ID)
    if is_stale(snapshot.quote_ts, max_age_seconds=60):
        flags.append(STALE_QUOTE)
    return flags
