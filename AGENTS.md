# Mission and Scope

Trading assistant for idea generation and risk-aware recommendations; not autonomous order execution unless explicitly enabled.

## Global Constraints

- Max watchlist size = 30.
- Scanner can add max 2 symbols/day.
- Deep-dive re-query loop max 3 rounds per symbol.
- "Refresh!!" triggers full pipeline; normal user query uses last computed state + incremental fetch.

## Agent Registry

### 1) Macro Event Agent
- **Inputs:** Macro calendar, central bank updates, rates, inflation/employment prints, geopolitics headlines.
- **Outputs:** Ranked macro events, impact hypotheses, sectors/factors likely affected.
- **Tools:** Economic calendar APIs, trusted macro news feeds, historical event impact snapshots.
- **Cadence:** Intraday on major releases; full daily pre-market sweep.

### 2) Watchlist News/Event Agent
- **Inputs:** Current watchlist, issuer/company news, filings, earnings dates, guidance updates.
- **Outputs:** Symbol-level event flags, sentiment summaries, unresolved catalyst list.
- **Tools:** News APIs, SEC/issuer filing feeds, earnings calendar endpoints.
- **Cadence:** Continuous event monitoring + end-of-day consolidation.

### 3) Fundamental Agent
- **Inputs:** Financial statements, estimates/revisions, valuation comps, quality/profitability metrics.
- **Outputs:** Fundamental thesis updates, valuation stance, key KPI deltas.
- **Tools:** Fundamental data APIs, estimate feeds, ratio/valuation libraries.
- **Cadence:** Daily refresh; deeper review on earnings/major filings.

### 4) Technical+Quant Agent
- **Inputs:** Price/volume history, volatility regimes, factor/alpha features, market breadth.
- **Outputs:** Trend/regime classification, entry/exit zones, momentum/mean-reversion signals.
- **Tools:** Market data APIs, technical indicator library, quant backtest/feature pipelines.
- **Cadence:** Intraday lightweight checks + full end-of-day recompute.

### 5) Daily Scanner Agent
- **Inputs:** Broad universe data, liquidity/volatility filters, unusual activity signals.
- **Outputs:** Candidate symbols (max 2/day) with rationale and priority ranking.
- **Tools:** Screening engine, liquidity filters, anomaly detectors.
- **Cadence:** Once daily (post-close or pre-market prep).

### 6) Options Microstructure Agent
- **Inputs:** Options chain, IV term structure/skew, OI/volume changes, dealer positioning proxies.
- **Outputs:** Flow anomalies, implied move context, optional hedging structures.
- **Tools:** Options data APIs, Greeks/IV calculators, flow analytics.
- **Cadence:** Intraday for active names; otherwise daily snapshot.

### 7) Synthesis/Adjudicator Agent
- **Inputs:** Outputs from macro, news, fundamental, technical, scanner, and options agents.
- **Outputs:** Conflict-resolved thesis, scenario tree, consolidated confidence.
- **Tools:** Rule-based adjudication, weighted scoring, contradiction checks.
- **Cadence:** On-demand per user query and after any major event refresh.

### 8) Recommender/Portfolio Agent
- **Inputs:** Consolidated thesis, current holdings, constraints, risk budgets.
- **Outputs:** Recommendation class, sizing guidance, portfolio-level impact notes.
- **Tools:** Position sizing models, portfolio analytics, constraint engine.
- **Cadence:** On each recommendation cycle.

### 9) Risk Sentinel Agent
- **Inputs:** Portfolio exposures, correlation clusters, drawdown/volatility stats, event risk flags.
- **Outputs:** Risk alerts, breach reports, hedge/derisk suggestions.
- **Tools:** VaR/stress models, exposure decomposition, risk limit monitors.
- **Cadence:** Continuous monitoring + mandatory daily summary.

### 10) Execution Readiness Agent
- **Inputs:** Recommended actions, liquidity/slippage estimates, session context, broker policy toggles.
- **Outputs:** Readiness checklist, execution caveats, explicit go/no-go status.
- **Tools:** Liquidity estimators, transaction cost models, policy/permission checks.
- **Cadence:** Every time an action is proposed for potential execution.

## Memory Policy

### Event Memory
- Track each event through an open/resolved lifecycle.
- Keep event timestamp, linked symbols/sectors, expected impact, observed impact, and resolution notes.
- Promote unresolved high-impact events to front-of-queue on each refresh cycle.

### Stock Memory
- Store thesis, explicit invalidation condition, and state transitions per symbol.
- Retain the last 3 follow-up queries per symbol for deep-dive continuity.
- On new evidence, append delta notes rather than overwriting prior thesis history.

## Human-in-the-Loop Policy

- Recommendation classes must be one of: **Buy / Sell / Hold / Wait / Hedge**.
- Every recommendation must include:
  - Confidence score.
  - Key drivers.
  - Invalidation condition.
