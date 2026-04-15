# Architecture

## 1) Context + Goals

Build an **IBKR-connected, event-aware, options-informed recommendation engine** that continuously ingests market and portfolio context, reasons across multiple specialist components, and produces actionable, risk-gated recommendations.

## 2) Layered Architecture

### Data Ingestion Layer
- IBKR account/position/order streams.
- Live and delayed market data (quotes, candles, options chain/greeks/IV).
- News feeds and macro/company event calendars.
- Trading calendar/session state and market microstructure signals.

### Feature / Analytics Layer
- Real-time feature computation (returns, volatility, regime signals, liquidity).
- Options-aware analytics (skew, term structure, implied vs realized vol, OI/volume shifts).
- Event impact features (pre/post event drift, surprise proxies, sentiment embeddings).
- Portfolio-aware metrics (exposure, concentration, beta, factor tilts, drawdown state).

### Agent Orchestration Layer
- LangGraph-based state machine coordinating deterministic flow + agent reasoning.
- Shared memory/state updates across symbol, event, and portfolio scopes.
- Parallel specialist execution with controlled synchronization points.

### Decision Layer
- Synthesis agent merges specialist outputs into coherent thesis + confidence.
- Recommender proposes trade/hold/trim/hedge actions with alternatives.
- Risk gates enforce policy, constraints, and position-level/portfolio-level limits.

### Delivery Layer
- Telegram notifications for proactive alerts and recommendation pushes.
- Query API for pull-based retrieval of latest rationale, signals, and recommendations.

## 3) LangGraph Design

### Shared State Schema
The graph maintains a typed shared state with scoped records:
- **Per symbol**: price/volume context, technical regime, options surface snapshot, signal set.
- **Per event**: event metadata (type/time/source), relevance score, expected impact, status.
- **Per portfolio snapshot**: positions, P&L, risk budget usage, constraints, active hedges.
- **Execution metadata**: node status, retries, timings, confidence, provenance links.

### Node Graph and Edges
Primary flow:

**Intake → Enrichment → Specialist Agents (parallel) → Synthesis Loop (max 3 re-asks) → Recommender → Risk Gate → Notify**

- **Intake**: normalize incoming trigger (hourly tick, event, or interrupt).
- **Enrichment**: hydrate state with latest market/options/news/portfolio context.
- **Specialist agents (parallel)**: technical, options, event/sentiment, portfolio/risk specialists.
- **Synthesis loop**: synthesizer resolves conflicts and can re-ask specialists up to 3 times.
- **Recommender**: produce candidate actions with rationale and confidence bands.
- **Risk Gate**: hard/soft checks (limits, liquidity, compliance, drawdown, concentration).
- **Notify**: publish approved outputs to Telegram + persist API-facing artifacts.

### Retry, Timeout, and Fallback Behaviors
- Per-node retry policy with bounded exponential backoff and jitter.
- Strict node timeouts; timed-out specialists yield degraded but usable partial outputs.
- Fallback hierarchy:
  1. Cached recent features/signals.
  2. Simplified heuristic recommender.
  3. “No-action / monitor” recommendation when confidence or data quality is insufficient.
- Circuit-breaker behavior for repeated upstream failures; emit operational alert.

## 4) Data Stores

- **Time-series store**: market bars, microstructure metrics, derived features.
- **Event store**: structured corporate/macro/news events and linkage to symbols.
- **Vector store**: embeddings for news, filings, and prior rationales for retrieval.
- **Recommendation log**: immutable record of recommendations, alternatives, and confidence.
- **Audit trail**: end-to-end decision provenance (inputs, node outputs, risk checks, delivery).

## 5) Latency Targets

- **Hourly batch cycle** for full-portfolio refresh and recommendation updates.
- **Event-driven interrupt path** when a large move is detected in open positions, triggering accelerated graph execution and rapid notification.
