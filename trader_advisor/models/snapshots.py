from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal


@dataclass(slots=True)
class SymbolMetadata:
    symbol: str
    con_id: str | None
    security_type: str
    primary_exchange: str | None
    currency: str
    multiplier: float | None = None
    lot_size: float | None = None
    is_tradable: bool = True
    source: str = "ibkr"
    as_of: datetime = field(default_factory=datetime.utcnow)


@dataclass(slots=True)
class PositionSnapshot:
    account_id: str
    symbol: str
    con_id: str | None
    quantity: float
    avg_cost: float | None
    mark_price: float | None
    market_value: float | None
    unrealized_pnl: float | None
    realized_pnl: float | None
    quote_ts: datetime | None
    snapshot_ts: datetime
    source: str = "ibkr"


@dataclass(slots=True)
class OptionPoint:
    expiration: str
    strike: float
    right: Literal["C", "P"]
    bid: float | None
    ask: float | None
    last: float | None
    iv: float | None
    delta: float | None
    gamma: float | None
    theta: float | None
    vega: float | None
    volume: int | None
    open_interest: int | None
    quote_ts: datetime | None


@dataclass(slots=True)
class OptionSurfaceSnapshot:
    underlying_symbol: str
    underlying_con_id: str | None
    underlying_spot: float | None
    snapshot_ts: datetime
    surface_points: list[OptionPoint]
    is_complete: bool
    quality_flags: list[str] = field(default_factory=list)
    source: str = "ibkr"


@dataclass(slots=True)
class EventRecord:
    event_id: str
    event_type: Literal["news", "calendar", "system"]
    title: str
    body: str | None
    symbols: list[str]
    provider: str | None
    event_ts: datetime
    ingested_ts: datetime = field(default_factory=datetime.utcnow)
    priority: Literal["low", "medium", "high"] = "medium"
    source: str = "system"
