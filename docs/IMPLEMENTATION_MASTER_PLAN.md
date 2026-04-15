# Implementation Master Plan

## Title and Purpose

This document is the canonical implementation roadmap for the full `Agentic_Stock_Trader_Advisor` system. It defines build order, contracts, safety gates, operational readiness, and evaluation standards so implementation remains consistent across contributors and phases.

This plan **must** be read and executed in conjunction with:
- `AGENTS.md` (global mission, constraints, and behavioral policy)
- all files in `docs/` (architecture, interfaces, risk framework, operations, memory, IBKR integration, and evaluation)

## Referenced Documentation

### Source Map

| Source Doc | Role | What it Constrains |
|---|---|---|
| `AGENTS.md` | Global mission, agent registry, memory policy, human-in-the-loop policy | Hard behavioral constraints (watchlist/scanner/re-query limits, recommendation vocabulary, cadence expectations, `Refresh!!` behavior) |
| `README.md` | Repository-level product intent | High-level scope and positioning of the advisor |
| `docs/ARCHITECTURE.md` | End-to-end architecture and graph flow | Layer boundaries, orchestration topology, fallback strategy, persistence shape |
| `docs/AGENT_COMPONENTS.md` | Agent responsibilities + strict JSON contracts | Agent I/O schemas, confidence semantics, validation/failure behavior |
| `docs/OPERATIONS.md` | Scheduling, runbook behavior, observability expectations | Cadences, SLOs, trigger semantics, stale/missing data handling |
| `docs/STRATEGY_AND_RISK.md` | Strategy families and machine-checkable risk controls | Recommender/risk requirements, scenario analysis, invalidation/risk format |
| `docs/EVENT_MEMORY.md` | Event lifecycle and impact tracking | Event state model, dedup logic, reaction windows, resolution notes |
| `docs/IBKR_INTEGRATION.md` | Broker interface contract and permissions policy | Read-only default, normalized models, freshness checks, trading flag gating |
| `docs/EVALUATION.md` | Evaluation and governance approach | Offline/online assessment, hallucination controls, audit requirements |

## Constraints to Enforce

The following are non-negotiable system constraints and must be enforced by code-level guards, schema checks, and runtime policy checks:

1. **Max watchlist size = 30**.
2. **Daily scanner add limit = 2 symbols/day**.
3. **Deep-dive re-query loop max = 3 rounds per symbol**.
4. **`Refresh!!` exact-match behavior**:
   - exact input `Refresh!!` => full recompute pipeline
   - all other queries => latest persisted state + incremental fetch
5. **Recommendation class vocabulary** must be: `Buy / Sell / Hold / Wait / Hedge`.
6. **Every recommendation must include**:
   - confidence score
   - key drivers
   - invalidation condition
7. **Execution policy**: read-only by default; order execution is disabled unless explicitly enabled via policy/config flag.

## End-to-End System Flow

Canonical execution flow:

`Intake -> Enrichment -> Specialist Agents (parallel) -> Synthesis loop -> Recommender -> Risk Sentinel/Gates -> Execution Readiness -> Delivery`

Mapping to existing design docs:
- **Intake + Enrichment** map to ingestion and state hydration stages in `docs/ARCHITECTURE.md`.
- **Specialist Agents (parallel)** map to specialist decomposition in `docs/ARCHITECTURE.md` and role-level definitions in `docs/AGENT_COMPONENTS.md`.
- **Synthesis loop** maps to the architecture’s conflict-resolution loop (max three re-asks).
- **Recommender + Risk Sentinel/Gates** map to decision layer and risk controls in `docs/ARCHITECTURE.md` and `docs/STRATEGY_AND_RISK.md`.
- **Execution Readiness** maps to execution safety checks and explicit trading enablement in `docs/IBKR_INTEGRATION.md` and `AGENTS.md`.
- **Delivery** maps to Telegram/API delivery path and operational templates in `docs/ARCHITECTURE.md` and `docs/OPERATIONS.md`.

## Phased Build Plan

### Phase 0 — Foundations
**Scope:** repo structure, shared schemas, configuration system, logging/tracing baseline.

### Phase 1 — IBKR Read-Only Adapter + Internal Models
**Scope:** broker connectivity in read-only mode, normalized models, capability/entitlement detection.

### Phase 2 — Data Quality + Freshness Controls
**Scope:** staleness thresholds, missing-field policy, market-hours-aware quality checks, quality flags.

### Phase 3 — Event + Stock Memory
**Scope:** durable event memory lifecycle, stock thesis memory, unresolved-event prioritization, per-symbol follow-up retention.

### Phase 4 — Specialist Agent Implementations
**Scope:** macro, watchlist news/event, fundamental, technical+quant, daily scanner, options microstructure implementations.

### Phase 5 — Synthesis/Adjudication Loop
**Scope:** conflict resolution, contradiction handling, bounded re-ask loop (max 3), consolidated thesis/confidence.

### Phase 6 — Recommender + Portfolio/Risk Controls
**Scope:** recommendation generation, sizing, invalidation rules, scenario checks, portfolio-aware gating.

### Phase 7 — Execution Readiness + Guardrails
**Scope:** pre-trade readiness checks, explicit go/no-go status, hard policy blocks for execution-disabled mode.

### Phase 8 — Operations Scheduling + Query Semantics
**Scope:** hourly/intrahour schedules, `Refresh!!` exact-match full recompute path, default incremental query mode.

### Phase 9 — Delivery Surfaces
**Scope:** Telegram digests/alerts/responses and API query surface with provenance-rich payloads.

### Phase 10 — Evaluation Harness
**Scope:** offline backtests, online calibration, hallucination/evidence controls, governance reporting.

## Acceptance Criteria by Phase

### Per-Phase Deliverables Checklist

#### Phase 0 — Foundations
- **Required modules/files**
  - `models/` schema package + version registry
  - `config/` typed runtime config
  - `observability/` logger, tracer, metrics bootstrapping
  - `orchestration/state.py` (or equivalent shared graph state model)
- **Input/output contracts**
  - Config load contract, run-context contract, trace-id propagation contract
- **Acceptance criteria**
  - System boots with deterministic config layering
  - Structured logs + trace ids emitted from all entrypoints
  - Schema package published and importable by all agents
- **Risks + mitigations**
  - Risk: schema drift early; mitigation: central schema registry + CI contract checks
- **Dependencies**
  - none

#### Phase 1 — IBKR Read-Only Adapter + Internal Models
- **Required modules/files**
  - `adapters/ibkr/client.py`
  - `adapters/ibkr/normalizers.py`
  - `models/snapshots.py` (`SymbolMetadata`, `PositionSnapshot`, `OptionSurfaceSnapshot`, `EventRecord`)
  - `policy/execution_mode.py`
- **Input/output contracts**
  - Adapter output must normalize into internal model schema with explicit nullability + source timestamps
- **Acceptance criteria**
  - Read-only endpoints operational
  - All execution calls hard-blocked when trading flag disabled
  - Capability detection exposed to downstream components
- **Risks + mitigations**
  - Risk: entitlement variability; mitigation: feature flags + graceful degradation paths
- **Dependencies**
  - Phase 0

#### Phase 2 — Data Quality + Freshness Controls
- **Required modules/files**
  - `quality/freshness.py`
  - `quality/validators.py`
  - `quality/flags.py`
- **Input/output contracts**
  - Every market/broker payload gets a quality envelope: freshness status, missing-field map, quality flags
- **Acceptance criteria**
  - Session-aware stale detection active
  - Missing fields represented as null + structured quality flags
  - Downstream action suppression available when freshness policy breached
- **Risks + mitigations**
  - Risk: false stale alarms off-hours; mitigation: trading-calendar-aware thresholds
- **Dependencies**
  - Phase 1

#### Phase 3 — Event + Stock Memory
- **Required modules/files**
  - `memory/event_store.py`
  - `memory/stock_store.py`
  - `memory/lifecycle.py`
- **Input/output contracts**
  - Event lifecycle: detected/active/updated/resolved/archived
  - Stock memory includes thesis, invalidation condition, state transitions, and last 3 follow-up queries
- **Acceptance criteria**
  - Event dedup by symbol+topic+time window
  - High-impact unresolved events promoted on refresh
  - Stock thesis updates append deltas (no destructive overwrite)
- **Risks + mitigations**
  - Risk: over-merging distinct events; mitigation: conservative merge thresholds + manual override tag
- **Dependencies**
  - Phase 2

#### Phase 4 — Specialist Agent Implementations
- **Required modules/files**
  - `agents/macro_event_agent.py`
  - `agents/watchlist_news_event_agent.py`
  - `agents/fundamental_agent.py`
  - `agents/technical_quant_agent.py`
  - `agents/daily_scanner_agent.py`
  - `agents/options_microstructure_agent.py`
- **Input/output contracts**
  - Agent contracts must conform to authoritative schemas and shared confidence conventions
- **Acceptance criteria**
  - Specialist agents runnable in parallel
  - Scanner enforces max 2 additions/day
  - Outputs include explicit confidence + caveats
- **Risks + mitigations**
  - Risk: feed sparsity by asset/time; mitigation: fallback heuristics + confidence penalties
- **Dependencies**
  - Phase 3

#### Phase 5 — Synthesis/Adjudication Loop
- **Required modules/files**
  - `agents/synthesis_adjudicator_agent.py`
  - `orchestration/synthesis_loop.py`
- **Input/output contracts**
  - Input: specialist outputs + memory context
  - Output: conflict-resolved thesis, scenario tree, consolidated confidence, contradiction log
- **Acceptance criteria**
  - Re-ask loop capped at 3 rounds per symbol
  - Contradictions surfaced and scored
  - Deterministic exit to recommender path
- **Risks + mitigations**
  - Risk: infinite/degenerate loop behavior; mitigation: hard cap + timeout + fallback verdict
- **Dependencies**
  - Phase 4

#### Phase 6 — Recommender + Portfolio/Risk Controls
- **Required modules/files**
  - `agents/recommender_portfolio_agent.py`
  - `risk/risk_sentinel.py`
  - `risk/constraints_engine.py`
  - `risk/invalidation_rules.py`
- **Input/output contracts**
  - Final recommendation payload must include class, confidence, key drivers, invalidation
- **Acceptance criteria**
  - Recommendation class constrained to Buy/Sell/Hold/Wait/Hedge
  - Portfolio/factor/concentration checks gate recommendations
  - Invalidation rules attached to each recommendation
- **Risks + mitigations**
  - Risk: recommendation/risk mismatch; mitigation: unified constraint engine + pre-delivery assertion checks
- **Dependencies**
  - Phase 5

#### Phase 7 — Execution Readiness + Guardrails
- **Required modules/files**
  - `agents/execution_readiness_agent.py`
  - `policy/trading_flag.py`
  - `risk/pre_trade_checks.py`
- **Input/output contracts**
  - Output must include explicit go/no-go and execution caveats
- **Acceptance criteria**
  - No execution when trading flag is disabled
  - Policy violations produce structured block reasons and audit entries
- **Risks + mitigations**
  - Risk: accidental order path exposure; mitigation: deny-by-default + startup mode banner + account allowlist
- **Dependencies**
  - Phase 6

#### Phase 8 — Operations Scheduling + Query Semantics
- **Required modules/files**
  - `ops/scheduler.py`
  - `ops/triggers.py`
  - `ops/query_router.py`
  - `ops/incidents.py`
- **Input/output contracts**
  - Query router contract distinguishing exact `Refresh!!` from all non-exact variants
- **Acceptance criteria**
  - Hourly pipeline at `HH:00 UTC`
  - Intrahour urgent trigger path operational with dedup cooldown
  - Full recompute executed only for exact `Refresh!!`
- **Risks + mitigations**
  - Risk: trigger storms/duplicates; mitigation: cooldown + severity escalation logic
- **Dependencies**
  - Phase 7

#### Phase 9 — Telegram/API Delivery Surfaces
- **Required modules/files**
  - `delivery/telegram_templates.py`
  - `delivery/telegram_dispatcher.py`
  - `delivery/api_server.py`
- **Input/output contracts**
  - Delivery payloads must include timestamps, caveats, confidence, and provenance IDs
- **Acceptance criteria**
  - Hourly digest, urgent alerts, and query responses rendered per runbook templates
  - API returns latest persisted + incremental context with as-of timestamps
- **Risks + mitigations**
  - Risk: user confusion on stale data; mitigation: mandatory freshness summary field in all responses
- **Dependencies**
  - Phase 8

#### Phase 10 — Evaluation Harness
- **Required modules/files**
  - `evaluation/offline_backtest.py`
  - `evaluation/online_calibration.py`
  - `evaluation/hallucination_guard.py`
  - `evaluation/reporting.py`
- **Input/output contracts**
  - Evaluation outputs include performance, calibration, source-evidence compliance, and governance artifacts
- **Acceptance criteria**
  - Offline event-study and hit-rate metrics reproducible
  - Online confidence calibration tracked over rolling windows
  - No-claim-without-source-data checks enforced in production output path
- **Risks + mitigations**
  - Risk: silent drift in confidence quality; mitigation: periodic recalibration and alerting on calibration decay
- **Dependencies**
  - Phase 9

## Contract-First Implementation Rules

1. All JSON schemas in `docs/AGENT_COMPONENTS.md` are **authoritative**.
2. Every inter-agent boundary must execute schema validation before accepting payloads.
3. Schema failures must emit structured error payloads containing:
   - schema id/version
   - failing JSON path
   - failure reason
   - offending value (or redacted token)
   - trace/provenance id
4. `additionalProperties: false` and confidence bounds in schema must be enforced at runtime.

## Risk and Governance

- Risk controls and recommender constraints must be implemented per `docs/STRATEGY_AND_RISK.md`.
- Order execution is **blocked** unless explicit trading flag is enabled.
- Every recommendation cycle must write an audit trail record including:
  - source inputs
  - intermediate agent outputs
  - risk gate decisions
  - final recommendation and delivery artifact IDs
  - timestamps and trace ids

## Validation & Evaluation Plan

- **Offline protocol:** event studies, directional hit-rate analysis, and risk-adjusted metrics.
- **Online protocol:** recommendation-outcome tracking and confidence calibration monitoring.
- **Hallucination controls:** enforce no-claim-without-source-data and attach evidence pointers for material claims.
- **Governance:** immutable logs for inputs/outputs/decisions per recommendation.

## Operational Readiness

### Operations Cadence Targets
- **Hourly refresh pipeline:** run at top of hour (`HH:00 UTC`), complete under 5 minutes under normal load.
- **Intrahour urgent trigger:** event-driven execution for large move thresholds, with cooldown-based dedup unless severity increases.
- **Default query mode:** latest persisted state + incremental updates.
- **Full recompute mode:** only on exact message `Refresh!!`.

### Stale/Missing Feed Behavior
- If required feeds are stale or missing:
  - return guarded outputs with explicit freshness caveats
  - trigger stale-data or missing-feed incident markers
  - suppress or downgrade actions requiring fresh data

### Incident Handling
- Raise incident events for missing/empty payloads, schema mismatches, and sustained upstream failures.
- Route incidents to operations alert channel with severity tags.
- Track per-agent latency (p50/p90/p99), error rates, stale-feed counts, and refresh success SLO.

## Decision Log

Maintain unresolved implementation decisions in the table below and update at least weekly.

| Decision ID | Topic | Options Under Consideration | Current Status | Owner | Due Date | Last Updated | Notes |
|---|---|---|---|---|---|---|---|
| D-001 | Storage backend for time-series + event + audit | Postgres+Timescale, ClickHouse, managed TSDB | Open | _TBD_ | _YYYY-MM-DD_ | _YYYY-MM-DD_ | Must satisfy retention + query latency targets |
| D-002 | Scheduler runtime | Native cron, APScheduler, workflow orchestrator | Open | _TBD_ | _YYYY-MM-DD_ | _YYYY-MM-DD_ | Must support hourly + urgent trigger semantics |
| D-003 | Alert routing strategy | Telegram only, Telegram + Pager bridge | Open | _TBD_ | _YYYY-MM-DD_ | _YYYY-MM-DD_ | Needs on-call escalation and dedup controls |
| D-004 | Regime classifier versioning | Static heuristics, ML classifier with model registry | Open | _TBD_ | _YYYY-MM-DD_ | _YYYY-MM-DD_ | Requires reproducibility + rollback |
| D-005 | Vector retrieval stack | Embedded local, external vector DB | Open | _TBD_ | _YYYY-MM-DD_ | _YYYY-MM-DD_ | Evaluate latency/cost and governance constraints |
| D-006 | Policy engine implementation | Inline rules, dedicated policy module | Open | _TBD_ | _YYYY-MM-DD_ | _YYYY-MM-DD_ | Must provide explainable block reasons |

## Appendices

### Appendix A — Build Order by Module

1. `models/`
2. `config/`
3. `adapters/`
4. `quality/`
5. `memory/`
6. `agents/`
7. `orchestration/`
8. `risk/`
9. `ops/`
10. `delivery/`
11. `evaluation/`

### Appendix B — Definition of Done Checklist

#### Functionality
- [ ] All phases implemented with passing acceptance criteria.
- [ ] End-to-end flow executes through delivery with bounded latency.
- [ ] `Refresh!!` and incremental query semantics behave exactly as specified.

#### Safety & Risk
- [ ] Recommendation vocabulary and required fields enforced.
- [ ] Risk gates active with hard/soft constraint handling.
- [ ] Execution blocked by default unless explicit trading flag enabled.

#### Observability
- [ ] Structured logs, traces, metrics, and incident markers emitted.
- [ ] SLO dashboards and alert routes configured.
- [ ] Stale/missing feed conditions visible in both ops and user-facing outputs.

#### Documentation & Governance
- [ ] Schemas and contracts documented and versioned.
- [ ] Decision log maintained with owners and due dates.
- [ ] Audit trail/provenance complete for each recommendation cycle.
