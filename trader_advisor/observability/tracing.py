from __future__ import annotations

from dataclasses import dataclass
import uuid


@dataclass(slots=True)
class TraceContext:
    trace_id: str


def new_trace() -> TraceContext:
    return TraceContext(trace_id=uuid.uuid4().hex)
