from __future__ import annotations

from typing import Literal


EventState = Literal["detected", "active", "updated", "resolved", "archived"]


def can_transition(old: EventState, new: EventState) -> bool:
    order = ["detected", "active", "updated", "resolved", "archived"]
    return order.index(new) >= order.index(old)
