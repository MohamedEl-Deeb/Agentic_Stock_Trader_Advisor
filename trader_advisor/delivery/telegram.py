from __future__ import annotations


def format_hourly_digest(timestamp_utc: str, portfolio_pnl: str, top_movers: str, risk_flags: str, new_signals: str, next_actions: str, freshness_summary: str) -> str:
    return (
        f"📈 Hourly Portfolio Digest ({timestamp_utc})\n\n"
        f"Portfolio P&L: {portfolio_pnl}\n"
        f"Top Movers: {top_movers}\n"
        f"Risk Flags: {risk_flags}\n"
        f"New Signals: {new_signals}\n"
        f"Next Actions: {next_actions}\n"
        f"Data Freshness: {freshness_summary}"
    )
