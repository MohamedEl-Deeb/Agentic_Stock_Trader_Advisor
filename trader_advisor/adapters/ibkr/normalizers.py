from __future__ import annotations

from datetime import datetime

from trader_advisor.models.snapshots import PositionSnapshot, SymbolMetadata


def normalize_symbol(raw: dict) -> SymbolMetadata:
    return SymbolMetadata(
        symbol=raw["symbol"],
        con_id=raw.get("con_id"),
        security_type=raw.get("security_type", "STK"),
        primary_exchange=raw.get("primary_exchange"),
        currency=raw.get("currency", "USD"),
    )


def normalize_position(raw: dict) -> PositionSnapshot:
    now = datetime.utcnow()
    return PositionSnapshot(
        account_id=raw["account_id"],
        symbol=raw["symbol"],
        con_id=raw.get("con_id"),
        quantity=float(raw["quantity"]),
        avg_cost=raw.get("avg_cost"),
        mark_price=raw.get("mark_price"),
        market_value=raw.get("market_value"),
        unrealized_pnl=raw.get("unrealized_pnl"),
        realized_pnl=raw.get("realized_pnl"),
        quote_ts=raw.get("quote_ts", now),
        snapshot_ts=raw.get("snapshot_ts", now),
    )
