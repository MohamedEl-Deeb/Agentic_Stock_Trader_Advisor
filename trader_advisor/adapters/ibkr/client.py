from __future__ import annotations

from trader_advisor.models.snapshots import PositionSnapshot
from trader_advisor.policy.trading_flag import assert_read_only
from trader_advisor.config.runtime import RuntimeConfig
from trader_advisor.adapters.ibkr.normalizers import normalize_position


class IbkrClient:
    def __init__(self, config: RuntimeConfig):
        self.config = config

    def get_positions(self, raws: list[dict]) -> list[PositionSnapshot]:
        return [normalize_position(raw) for raw in raws]

    def place_order(self, _payload: dict) -> None:
        assert_read_only(self.config)
