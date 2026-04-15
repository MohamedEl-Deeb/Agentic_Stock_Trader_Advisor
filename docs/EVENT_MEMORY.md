# Event Memory

## 1) Event lifecycle states

- Detected → Active → Updated → Resolved → Archived.

## 2) Dedup/entity resolution

- Merge updates into the same `event_id` by symbol + topic + timestamp window.

## 3) Impact measurement

- Track price/volume/volatility reaction windows (for example: +5m, +1h, +1d).
- Measure relative move versus sector/index baseline.

## 4) Resolution summary

- “What changed, what was priced in, lessons for future similar events.”
