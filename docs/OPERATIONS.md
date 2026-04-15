# Operations Runbook

## 1) Schedules

### Hourly refresh pipeline
- **Cadence:** Run at the top of every hour (`HH:00 UTC`) using the scheduler.
- **Purpose:** Rebuild the latest portfolio state, market context, and decision-ready outputs.
- **Pipeline stages:**
  1. Ingest latest market and account feeds.
  2. Validate feed completeness and freshness.
  3. Compute incremental portfolio/strategy updates.
  4. Generate hourly digest artifacts for user-facing channels.
  5. Persist state snapshot and metrics.
- **SLO target:** End-to-end completion in less than 5 minutes for normal market load.

### Intrahour urgent trigger
- **Trigger condition:** Fire immediately when an active position exceeds configured large-move thresholds (for example: absolute move, volatility spike, or stop-loss proximity).
- **Execution mode:** Event-driven, outside the hourly batch cadence.
- **Action path:**
  1. Pull latest incremental data for impacted symbols.
  2. Re-evaluate risk and position recommendations.
  3. Emit urgent Telegram alert and log incident marker.
- **Deduplication:** Suppress duplicate urgent alerts within a cool-down window unless severity increases.

## 2) Query Behavior

### Default behavior
- Respond from **latest persisted state + incremental updates**.
- Avoid full recomputation to minimize latency and operational cost.
- If a required feed is stale/missing, return a guarded response with explicit freshness caveats.

### Full recompute command
- Perform full recomputation **only** when the incoming user message exactly matches:
  - `Refresh!!`
- Any non-exact variant (e.g., `refresh`, `Refresh!`, `Refresh!!!`, additional text) must continue to use default behavior.

## 3) Telegram Integration

### Hourly digest template
```text
📈 Hourly Portfolio Digest ({timestamp_utc})

Portfolio P&L: {portfolio_pnl}
Top Movers: {top_movers}
Risk Flags: {risk_flags}
New Signals: {new_signals}
Next Actions: {next_actions}
Data Freshness: {freshness_summary}
```

### Urgent alert template
```text
🚨 Urgent Position Alert ({timestamp_utc})

Symbol: {symbol}
Move: {move_percent} ({move_window})
Current Position: {position_summary}
Risk Impact: {risk_impact}
Recommended Action: {recommended_action}
Confidence: {confidence}
```

### On-demand query response template
```text
🤖 Advisor Response

Query: {user_query}
Answer: {answer_summary}
Key Drivers: {key_drivers}
Suggested Trade/Adjustment: {suggested_action}
Caveats: {caveats}
As-of: {as_of_timestamp_utc}
```

## 4) Observability

Track the following metrics and alerts continuously:

- **Per-agent latency**
  - p50/p90/p99 latency by agent and workflow step.
  - Alert when p99 breaches threshold for 3 consecutive windows.

- **Error rates**
  - Error ratio by agent (`errors / total_runs`) and by error class.
  - Alert on sudden spikes and sustained elevated baseline.

- **Stale-data alerts**
  - Detect when any required dataset exceeds max freshness window.
  - Surface stale sources in user-facing responses and operations dashboards.

- **Missing-feed alerts**
  - Detect absent/empty feed payloads and schema mismatches.
  - Trigger incident event with feed name, last-seen timestamp, and impacted agents.

Recommended implementation pattern:
- Export metrics to a time-series backend.
- Define SLO dashboards for refresh success rate and urgent alert timeliness.
- Wire alert routing to on-call Telegram channel with severity tags.
