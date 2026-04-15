from __future__ import annotations

from typing import Literal

from trader_advisor.config.runtime import RuntimeConfig


ExecutionMode = Literal["read_only", "trading_enabled"]


def current_mode(config: RuntimeConfig) -> ExecutionMode:
    return "trading_enabled" if config.ibkr_enable_trading else "read_only"
