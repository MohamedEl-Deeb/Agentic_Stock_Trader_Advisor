from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class StockMemory:
    symbol: str
    thesis: str
    invalidation_condition: str
    transitions: list[str] = field(default_factory=list)
    deltas: list[str] = field(default_factory=list)
    follow_ups: list[str] = field(default_factory=list)

    def add_follow_up(self, query: str) -> None:
        self.follow_ups.append(query)
        self.follow_ups = self.follow_ups[-3:]


@dataclass
class StockStore:
    _stocks: dict[str, StockMemory] = field(default_factory=dict)

    def upsert(self, memory: StockMemory) -> None:
        existing = self._stocks.get(memory.symbol)
        if existing:
            existing.deltas.extend(memory.deltas)
            existing.transitions.extend(memory.transitions)
            existing.thesis = memory.thesis
            existing.invalidation_condition = memory.invalidation_condition
            return
        self._stocks[memory.symbol] = memory

    def get(self, symbol: str) -> StockMemory | None:
        return self._stocks.get(symbol)
