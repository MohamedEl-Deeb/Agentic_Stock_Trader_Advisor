from __future__ import annotations

from trader_advisor.config.runtime import RuntimeConfig


def trading_enabled(config: RuntimeConfig) -> bool:
    return config.ibkr_enable_trading


def assert_read_only(config: RuntimeConfig) -> None:
    if config.ibkr_enable_trading:
        return
    raise PermissionError("Trading calls are blocked in read-only mode")
