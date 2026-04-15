# Codebase Guide

This guide explains the current code layout and how responsibilities are divided.

## Top-level structure

- `trader_advisor/` — core package
- `docs/` — design docs and contributor docs
- `tests/` — pytest test suite
- `pyproject.toml` — package/test configuration
- `mkdocs.yml` — docs website configuration

## Package walkthrough

### `trader_advisor/app.py`

- Main query handling entrypoint: `handle_query(user_query, symbol="SPY")`
- Loads runtime config
- Chooses incremental vs full recompute path
- Produces recommendation payload

### `trader_advisor/config/`

- `runtime.py` contains `RuntimeConfig` and environment loading
- Defines key policy limits and feature flags

### `trader_advisor/orchestration/`

- `pipeline.py` decides query path (`incremental` vs `full_recompute`)
- `state.py` enforces watchlist/scanner/re-query constraints
- `synthesis_loop.py` contains bounded synthesis re-query behavior

### `trader_advisor/models/`

- `recommendation.py` defines recommendation schema and validation
- `snapshots.py` defines normalized snapshot models

### `trader_advisor/agents/`

Specialist and decision agents (macro, news/events, technical, options, synthesis, recommender, risk, execution readiness).

### `trader_advisor/risk/`

- Contains constraint checks, invalidation rules, pre-trade checks, and risk sentinel logic

### `trader_advisor/memory/`

- Event memory store and stock thesis memory lifecycle support

### `trader_advisor/adapters/ibkr/`

- IBKR client contract and normalization logic for broker data

### `trader_advisor/delivery/`

- Telegram formatting and query response payload rendering

### `trader_advisor/observability/`

- Structured logging and tracing utilities

### `trader_advisor/evaluation/`

- Harness for evaluation/backtest-style analysis routines

## Tests

- `tests/test_constraints.py` validates policy constraints and recommendation required fields
- `tests/test_memory.py` validates stock follow-up truncation behavior

## Recommended contributor workflow

1. Implement feature in scoped module.
2. Add/adjust tests in `tests/`.
3. Run `pytest` locally.
4. Update relevant docs page under `docs/`.
5. Rebuild docs (`mkdocs build`) before opening PR.
