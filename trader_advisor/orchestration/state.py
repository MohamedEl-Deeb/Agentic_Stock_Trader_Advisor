from __future__ import annotations

from dataclasses import dataclass, field

from trader_advisor.config.runtime import RuntimeConfig


@dataclass
class AdvisorState:
    watchlist: list[str] = field(default_factory=list)
    scanner_additions_today: list[str] = field(default_factory=list)
    symbol_requery_counts: dict[str, int] = field(default_factory=dict)

    def enforce_watchlist_limit(self, config: RuntimeConfig) -> None:
        if len(self.watchlist) > config.max_watchlist_size:
            raise ValueError("Watchlist exceeds max size")

    def can_add_from_scanner(self, config: RuntimeConfig) -> bool:
        return len(self.scanner_additions_today) < config.scanner_daily_add_limit

    def mark_scanner_add(self, symbol: str, config: RuntimeConfig) -> None:
        if not self.can_add_from_scanner(config):
            raise ValueError("Scanner daily add limit reached")
        self.scanner_additions_today.append(symbol)

    def increment_requery(self, symbol: str, config: RuntimeConfig) -> int:
        count = self.symbol_requery_counts.get(symbol, 0) + 1
        if count > config.max_requery_rounds:
            raise ValueError("Deep-dive re-query limit reached")
        self.symbol_requery_counts[symbol] = count
        return count
