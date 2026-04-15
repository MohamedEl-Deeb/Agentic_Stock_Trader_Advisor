# Evaluation

## 1. Offline backtesting protocol

- Event studies to measure recommendation behavior around key market-moving events.
- Strategy hit-rate analysis to track directional accuracy and outcome consistency.
- Risk-adjusted performance metrics (for example, Sharpe-like and drawdown-aware measures) to evaluate returns relative to risk.

## 2. Online evaluation

- Recommendation outcome tracking to compare predicted versus realized outcomes over time.
- Calibration analysis of confidence scores to ensure stated confidence aligns with empirical success frequency.

## 3. Hallucination controls

- Enforce **"No-claim-without-source-data"** checks before emitting recommendation rationale.
- Require the synthesis agent to attach evidence pointers derived from upstream agent outputs for every substantive claim.

## 4. Governance

- Maintain an audit log of inputs, outputs, and decisions for each recommendation.
