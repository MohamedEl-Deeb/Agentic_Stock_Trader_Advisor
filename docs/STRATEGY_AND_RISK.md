# Strategy and Risk Framework

## 1) Strategy Families

The advisor should support multiple, clearly separated strategy families so recommendations are diversified by logic rather than only by ticker:

- **Trend-following**
  - Momentum continuation setups (breakouts, moving-average alignment, relative strength leadership).
  - Works best in persistent directional markets.
- **Mean reversion**
  - Reversion-to-average setups after statistically stretched price/volatility moves.
  - Often better in range-bound or overextended markets.
- **Event-driven**
  - Positioning around scheduled and unscheduled catalysts (macro releases, guidance updates, regulatory headlines, M&A).
  - Includes pre-event posture and post-event reaction rules.
- **Earnings-volatility**
  - Tactics around implied vs. realized volatility before/after earnings.
  - Includes directional and non-directional structures with explicit post-earnings risk decay assumptions.
- **Options-structure ideas**
  - Defined-risk constructions (spreads, collars, butterflies, calendars) selected for thesis expression and capital efficiency.
  - Strategy selection should map to outlook, volatility regime, and risk budget.

## 2) Portfolio-Aware Recommender

Recommendations must be portfolio-aware, not single-idea isolated:

- Evaluate **current positions**, net/gross exposure, sector and factor tilts, and beta profile.
- Check **correlation overlap** with existing holdings to avoid hidden concentration.
- Consider **marginal portfolio impact** of each new action (expected return contribution vs. incremental risk).
- Prefer suggestions that improve portfolio efficiency (e.g., better diversification or superior risk-adjusted payoff).
- Flag when a proposed trade increases concentration, directional skew, or volatility exposure beyond policy limits.

## 3) What-If Engine

Include scenario analysis before finalizing recommendations:

- Provide standard scenario templates:
  - **Bull / Base / Bear** market paths.
  - **Vol crush / Vol spike** regimes.
  - **Gap risk** events (overnight earnings surprise, macro shock, geopolitical headline).
- For each scenario, estimate:
  - Position-level P/L range.
  - Portfolio-level drawdown and recovery profile.
  - Sensitivity to price, volatility, and correlation shifts.
- Surface scenario-based actions (reduce, hedge, hold, add) tied to pre-defined thresholds.

## 4) Risk Controls

Risk controls are mandatory and machine-checkable:

- **Max position sizing policy**
  - Cap single-name risk as a percent of portfolio NAV and as a percent of daily traded liquidity.
  - Tighter caps for high-volatility names and event windows.
- **Stops and invalidations**
  - Every recommendation must include an invalidation condition (price, thesis, or catalyst-based).
  - Stop logic should account for volatility regime to avoid noise-driven exits.
- **Drawdown controls**
  - Enforce strategy-level and portfolio-level drawdown brakes.
  - Automatically reduce risk budgets after drawdown thresholds are breached.
- **Concentration limits**
  - Hard limits by name, sector, factor, and correlated cluster.
  - Prevent duplicate risk through highly correlated positions.

## 5) Recommendation Format

Each recommendation should be emitted in a structured, auditable schema:

- **Action**: Buy / Sell / Hedge / Reduce / Hold.
- **Timing**: Immediate, staged entry, or event-tied execution window.
- **Trigger**: Quantified condition for entry/adjustment (price level, volatility level, event outcome).
- **Risk**: Position size, stop/invalidation, max loss estimate, and key scenario vulnerabilities.
- **Confidence**: Score with rationale (signal quality, regime fit, data reliability).
- **Alternatives**: At least one fallback trade or hedge if the primary setup fails validation.

Suggested compact output template:

```text
Recommendation:
- Action:
- Timing:
- Trigger:
- Risk:
- Confidence:
- Alternatives:
```
