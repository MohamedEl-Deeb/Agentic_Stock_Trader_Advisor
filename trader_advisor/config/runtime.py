from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(slots=True)
class RuntimeConfig:
    max_watchlist_size: int = 30
    scanner_daily_add_limit: int = 2
    max_requery_rounds: int = 3
    full_refresh_phrase: str = "Refresh!!"
    ibkr_enable_trading: bool = False

    @classmethod
    def load(cls) -> "RuntimeConfig":
        return cls(
            max_watchlist_size=int(os.getenv("MAX_WATCHLIST_SIZE", "30")),
            scanner_daily_add_limit=int(os.getenv("SCANNER_DAILY_ADD_LIMIT", "2")),
            max_requery_rounds=int(os.getenv("MAX_REQUERY_ROUNDS", "3")),
            full_refresh_phrase=os.getenv("FULL_REFRESH_PHRASE", "Refresh!!"),
            ibkr_enable_trading=os.getenv("IBKR_ENABLE_TRADING", "false").lower() == "true",
        )
