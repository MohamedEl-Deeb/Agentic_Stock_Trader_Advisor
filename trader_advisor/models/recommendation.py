from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal


RecommendationClass = Literal["Buy", "Sell", "Hold", "Wait", "Hedge"]
VALID_RECOMMENDATIONS: set[str] = {"Buy", "Sell", "Hold", "Wait", "Hedge"}


@dataclass(slots=True)
class Recommendation:
    symbol: str
    action: RecommendationClass
    confidence: float
    key_drivers: list[str]
    invalidation_condition: str
    timing: str = "Immediate"
    trigger: str = "At market"
    risk_notes: list[str] = field(default_factory=list)
    alternatives: list[str] = field(default_factory=list)
    as_of: datetime = field(default_factory=datetime.utcnow)

    def validate(self) -> None:
        if self.action not in VALID_RECOMMENDATIONS:
            raise ValueError(f"Invalid action: {self.action}")
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError("confidence must be between 0 and 1")
        if not self.key_drivers:
            raise ValueError("key_drivers are required")
        if not self.invalidation_condition:
            raise ValueError("invalidation_condition is required")
