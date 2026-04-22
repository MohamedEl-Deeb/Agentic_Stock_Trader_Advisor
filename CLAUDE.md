# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

A **multi-agent, risk-aware stock trading advisor** connected to Interactive Brokers (IBKR). It ingests fundamentals, technical/quant signals, macro events, options microstructure, and portfolio context to produce structured, auditable recommendations (Buy / Sell / Hold / Wait / Hedge). It is an **advisory system, not an autonomous execution engine** — live order placement is off by default and requires an explicit flag.

## Commands

```bash
# Install (editable mode)
pip install -e .
pip install pytest mkdocs mkdocs-material

# Run all tests
pytest

# Run a single test file
pytest tests/test_constraints.py

# Sample advisor query
python - <<'PY'
from trader_advisor.app import handle_query
print(handle_query("What should I do with SPY?", symbol="SPY"))
PY

# Trigger full pipeline recompute (exact phrase required, case-sensitive)
python - <<'PY'
from trader_advisor.app import handle_query
print(handle_query("Refresh!!", symbol="SPY"))
PY

# Docs site (live reload)
mkdocs serve        # http://127.0.0.1:8000
mkdocs build        # static output → site/
```

## Runtime Configuration (Environment Variables)

| Variable | Default | Effect |
|---|---|---|
| `MAX_WATCHLIST_SIZE` | `30` | Hard cap on watched symbols |
| `SCANNER_DAILY_ADD_LIMIT` | `2` | Scanner can add at most N symbols per day |
| `MAX_REQUERY_ROUNDS` | `3` | Synthesis loop re-ask ceiling |
| `FULL_REFRESH_PHRASE` | `Refresh!!` | Exact phrase that triggers full recompute |
| `IBKR_ENABLE_TRADING` | `false` | Must be `true` to allow order placement |

## Architecture

### Request Flow

```
handle_query()
  → choose_pipeline_path()   # "incremental" or "full_recompute" (exact phrase match)
  → run_recommender()        # produces Recommendation dataclass
```

The full intended LangGraph pipeline is:

**Intake → Enrichment → Specialist Agents (parallel) → Synthesis Loop (≤3 re-asks) → Recommender → Risk Gate → Notify (Telegram / Query API)**

### Specialist Agents (`trader_advisor/agents/`)

Each agent is a standalone module with a single `run_*` function. They are meant to run in parallel during the enrichment phase:

| Agent | Role |
|---|---|
| `macro_event_agent` | Macro calendar, rates, geopolitical impact |
| `watchlist_news_event_agent` | Symbol-level news, filings, earnings flags |
| `fundamental_agent` | Financials, valuation, KPI deltas |
| `technical_quant_agent` | Trend/regime classification, entry/exit zones |
| `options_microstructure_agent` | IV surface, skew, OI/flow anomalies |
| `daily_scanner_agent` | Universe scan; adds ≤2 symbols/day to watchlist |
| `synthesis_adjudicator_agent` | Merges all signals; detects contradictions; drives re-ask loop |
| `recommender_portfolio_agent` | Produces final `Recommendation`; portfolio-aware sizing |
| `execution_readiness_agent` | Liquidity/slippage checks; go/no-go for execution |

### Orchestration (`trader_advisor/orchestration/`)

- **`pipeline.py`** — routes to `incremental` vs `full_recompute` path based on exact phrase match.
- **`state.py` (`AdvisorState`)** — enforces watchlist cap, scanner daily-add limit, and per-symbol re-query count. Raises `ValueError` on breach; callers must handle.
- **`synthesis_loop.py` (`bounded_synthesis`)** — calls the synthesis callback up to `max_requery_rounds` times; stops early if `contradiction` is resolved; appends `"warning"` key when the ceiling is hit.

### Memory (`trader_advisor/memory/`)

Two independent stores with append-only mutation semantics:

- **`EventStore`** — tracks macro/news/company events through a forward-only state machine: `detected → active → updated → resolved → archived`. `upsert()` silently rejects backward transitions. Deduplicates on 30-minute buckets. `unresolved_high_impact(threshold=0.7)` surfaces events for the re-query queue.
- **`StockStore`** — holds per-symbol thesis, invalidation condition, and transition/delta log. `upsert()` **appends** deltas and transitions rather than overwriting them; thesis and invalidation condition are updated. `follow_ups` is capped at 3 entries (rolling window via `add_follow_up`).

### Models (`trader_advisor/models/`)

- **`Recommendation`** — the canonical output struct. `validate()` enforces: action ∈ `{Buy, Sell, Hold, Wait, Hedge}`, confidence ∈ `[0, 1]`, non-empty `key_drivers`, non-empty `invalidation_condition`.
- **`PositionSnapshot`** / snapshot models — normalized IBKR position objects.

### Risk (`trader_advisor/risk/`)

- **`constraints_engine.py`** — `check_concentration(weight, max_weight=0.1)` and `check_liquidity(notional, adv, max_pct_adv=0.05)`.
- **`pre_trade_checks.py`** — assembles a liquidity/slippage readiness dict; consumed by the execution readiness agent.
- **`invalidation_rules.py`** — thesis invalidation logic.

### Quality / Data Freshness (`trader_advisor/quality/`)

- **`freshness.py`** — `is_stale(ts, max_age_seconds)` returns `True` for `None` timestamps.
- **`validators.py`** — emits quality flags (`STALE_QUOTE`, `MISSING_CON_ID`) for position snapshots. Staleness threshold for positions is 60 s.
- **`flags.py`** — string constants for quality flags.

### IBKR Adapter (`trader_advisor/adapters/ibkr/`)

- `IbkrClient.get_positions()` normalizes raw IBKR dicts → `PositionSnapshot` list.
- `IbkrClient.place_order()` calls `assert_read_only()` — raises `PermissionError` unless `IBKR_ENABLE_TRADING=true`.
- Keep all broker-specific logic inside this adapter. Internal components consume only normalized models.

### Delivery (`trader_advisor/delivery/`)

- **`telegram.py`** — `format_hourly_digest()` produces the proactive notification string.
- **`query_api.py`** — pull-based response rendering.

### Observability (`trader_advisor/observability/`)

- Structured logging (`logging.py`) and tracing (`tracing.py`) utilities. Use these rather than bare `print`/`logging` calls.

## Key Invariants

- `Recommendation.validate()` must always be called before returning a recommendation — `run_recommender()` already does this.
- `AdvisorState` constraint checks raise `ValueError`; callers are responsible for handling breach errors gracefully.
- The system is **read-only by default**. Any code path that reaches `place_order` will raise `PermissionError` unless the flag is explicitly enabled.
- Event state transitions are forward-only. Never set `state` on an `EventMemory` directly; always go through `EventStore.upsert()`.
- New evidence for a stock should be appended as `deltas` — do not overwrite existing thesis history.

## Strategy Families

When adding new signal logic, classify it under one of these families (defined in `docs/STRATEGY_AND_RISK.md`):
- **Trend-following** — momentum/breakout/MA alignment
- **Mean reversion** — statistically stretched moves
- **Event-driven** — pre/post catalyst positioning
- **Earnings-volatility** — IV vs realized vol around earnings
- **Options-structure** — defined-risk constructions (spreads, collars, butterflies)

## Documentation

Extended design specs live under `docs/`:
- `ARCHITECTURE.md` — LangGraph node graph, data stores, latency targets
- `STRATEGY_AND_RISK.md` — strategy families, risk controls, what-if engine
- `IBKR_INTEGRATION.md` — normalized model contracts, data quality thresholds, safety rules
- `AGENT_COMPONENTS.md` / `IMPLEMENTATION_MASTER_PLAN.md` — agent specs and roadmap
- `EVALUATION.md` / `EVENT_MEMORY.md` / `OPERATIONS.md` — evaluation harness and ops docs
