from __future__ import annotations


def compute_risk_alerts(drawdown: float, concentration_breach: bool, stale_data: bool) -> list[str]:
    alerts: list[str] = []
    if drawdown < -0.08:
        alerts.append("drawdown_brake")
    if concentration_breach:
        alerts.append("concentration_limit")
    if stale_data:
        alerts.append("stale_data")
    return alerts
