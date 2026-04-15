from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from trader_advisor.memory.lifecycle import EventState, can_transition


@dataclass(slots=True)
class EventMemory:
    event_id: str
    symbol: str
    topic: str
    state: EventState
    ts: datetime
    expected_impact: str
    observed_impact: str | None = None
    resolution_notes: str | None = None
    severity: float = 0.0


@dataclass
class EventStore:
    _events: dict[str, EventMemory] = field(default_factory=dict)

    def upsert(self, event: EventMemory) -> None:
        existing = self._events.get(event.event_id)
        if existing and not can_transition(existing.state, event.state):
            return
        self._events[event.event_id] = event

    def dedup_key(self, symbol: str, topic: str, ts: datetime) -> str:
        bucket = ts.replace(minute=(ts.minute // 30) * 30, second=0, microsecond=0)
        return f"{symbol}:{topic}:{bucket.isoformat()}"

    def unresolved_high_impact(self, threshold: float = 0.7) -> list[EventMemory]:
        return [
            e
            for e in self._events.values()
            if e.state not in {"resolved", "archived"} and e.severity >= threshold
        ]
