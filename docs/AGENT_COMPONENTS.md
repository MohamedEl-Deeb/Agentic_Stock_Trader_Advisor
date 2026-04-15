# AGENT_COMPONENTS

This document defines the core agents for the `Agentic_Stock_Trader_Advisor` system and their interface contracts.

## 1) Event Intelligence Agent

### Responsibilities
- Monitor and normalize market-moving events (earnings, guidance updates, macro releases, regulatory filings, M&A, analyst actions, unusual options activity).
- Build a deduplicated event timeline and maintain event lifecycle state (`detected -> confirmed -> resolved`).
- Estimate first-order market impact and uncertainty window.
- Provide downstream agents with event context and confidence metadata.

### Required Inputs
- Real-time news/feed stream (headline, source, timestamp, url).
- Earnings calendar (scheduled and reported values).
- Macro calendar/feed (CPI, NFP, FOMC, rates decisions, surprises).
- Corporate filings feed (8-K, 10-Q, 10-K, S-1, proxy).
- Symbol metadata + sector/industry mappings.
- Intraday OHLCV + pre/post-market prints for impacted symbols.
- Optional: social sentiment and analyst revision feed.

### Output JSON Contract (Strict Schema)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agentic-stock-trader-advisor/schemas/event-summary.schema.json",
  "title": "EventSummary",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "event_id",
    "status",
    "timeline",
    "impacted_symbols",
    "impact_stats"
  ],
  "properties": {
    "event_id": {
      "type": "string",
      "pattern": "^[A-Z0-9_\\-:.]{8,64}$",
      "description": "Stable unique identifier across retries and updates."
    },
    "status": {
      "type": "string",
      "enum": ["detected", "confirmed", "monitoring", "resolved", "cancelled"]
    },
    "timeline": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["ts_utc", "phase", "note"],
        "properties": {
          "ts_utc": { "type": "string", "format": "date-time" },
          "phase": {
            "type": "string",
            "enum": ["detected", "validated", "market_open_reaction", "intra_day_update", "postmortem"]
          },
          "note": { "type": "string", "minLength": 1, "maxLength": 500 },
          "source": { "type": "string", "maxLength": 120 }
        }
      }
    },
    "impacted_symbols": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["symbol", "impact_direction", "relevance"],
        "properties": {
          "symbol": { "type": "string", "pattern": "^[A-Z.]{1,10}$" },
          "impact_direction": { "type": "string", "enum": ["bullish", "bearish", "mixed", "unknown"] },
          "relevance": { "type": "number", "minimum": 0, "maximum": 1 }
        }
      }
    },
    "impact_stats": {
      "type": "object",
      "additionalProperties": false,
      "required": ["severity", "expected_horizon", "volatility_regime", "confidence"],
      "properties": {
        "severity": { "type": "number", "minimum": 0, "maximum": 1 },
        "expected_horizon": {
          "type": "string",
          "enum": ["intraday", "1-3d", "1-2w", "1-3m", "structural"]
        },
        "volatility_regime": { "type": "string", "enum": ["low", "normal", "high", "event-driven"] },
        "confidence": { "type": "number", "minimum": 0, "maximum": 1 },
        "surprise_score": { "type": "number", "minimum": -10, "maximum": 10 },
        "liquidity_stress": { "type": "number", "minimum": 0, "maximum": 1 }
      }
    }
  }
}
```

### Decision Heuristics and Confidence Scoring
- Source trust weighting: primary filings/exchanges > issuer PR > tier-1 media > social.
- Novelty score: penalize repeated/derivative headlines; boost first verified disclosure.
- Magnitude score: earnings surprise, guidance delta, macro surprise, spread widening, gap size.
- Cross-asset confirmation: moves in peers, sector ETFs, index futures, rates, and vol products.
- Confidence = weighted blend of `(source_quality, data_completeness, cross_signal_agreement, latency_penalty)`.

### Failure Modes and Fallback
- **Missing event metadata**: emit minimal event with `status=detected`, reduced confidence, request enrichment.
- **Conflicting sources**: downgrade status to `monitoring`, include both hypotheses in timeline notes.
- **Stale feed / high latency**: mark latency warning and fallback to prior known event state.
- **Symbol mapping failure**: attach event to sector/index proxy and route to manual review queue.

---

## 2) Multi-Factor Stock Analysis Agent

### Responsibilities
- Produce symbol-level analysis by synthesizing fundamental, technical, quantitative, and options signals.
- Convert raw signals into normalized scores, regime tags, and directional bias.
- Detect contradictions between factor families and represent uncertainty explicitly.

### Required Inputs
- OHLCV (intraday + daily).
- Fundamental feed (income statement, balance sheet, cash flow, estimates, revisions, valuation multiples).
- Option chain Greeks + implied vol surface + volume/open interest skews.
- Event Summary objects from Event Intelligence Agent.
- Market/sector benchmark series (SPY/QQQ/sector ETFs, yields, VIX term structure).
- Short interest, borrow rate, insider/institutional flow (if available).

### Output JSON Contract (Strict Schema)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agentic-stock-trader-advisor/schemas/stock-analysis.schema.json",
  "title": "StockAnalysis",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "symbol",
    "as_of_utc",
    "fundamental",
    "technical",
    "quant",
    "options_signals",
    "overall_bias",
    "confidence"
  ],
  "properties": {
    "symbol": { "type": "string", "pattern": "^[A-Z.]{1,10}$" },
    "as_of_utc": { "type": "string", "format": "date-time" },
    "fundamental": {
      "type": "object",
      "additionalProperties": false,
      "required": ["score", "signals"],
      "properties": {
        "score": { "type": "number", "minimum": -1, "maximum": 1 },
        "signals": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["name", "value", "z_score", "direction"],
            "properties": {
              "name": { "type": "string" },
              "value": { "type": ["number", "string", "null"] },
              "z_score": { "type": "number", "minimum": -6, "maximum": 6 },
              "direction": { "type": "string", "enum": ["bullish", "bearish", "neutral"] }
            }
          }
        },
        "quality_flags": { "type": "array", "items": { "type": "string" } }
      }
    },
    "technical": {
      "type": "object",
      "additionalProperties": false,
      "required": ["score", "trend", "momentum", "volatility"],
      "properties": {
        "score": { "type": "number", "minimum": -1, "maximum": 1 },
        "trend": { "type": "string", "enum": ["up", "down", "sideways"] },
        "momentum": { "type": "number", "minimum": -1, "maximum": 1 },
        "volatility": { "type": "number", "minimum": 0, "maximum": 5 },
        "key_levels": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "support": { "type": "array", "items": { "type": "number" } },
            "resistance": { "type": "array", "items": { "type": "number" } }
          }
        }
      }
    },
    "quant": {
      "type": "object",
      "additionalProperties": false,
      "required": ["score", "alpha_factors", "risk_factors"],
      "properties": {
        "score": { "type": "number", "minimum": -1, "maximum": 1 },
        "alpha_factors": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["name", "exposure", "expected_contribution"],
            "properties": {
              "name": { "type": "string" },
              "exposure": { "type": "number", "minimum": -5, "maximum": 5 },
              "expected_contribution": { "type": "number", "minimum": -1, "maximum": 1 }
            }
          }
        },
        "risk_factors": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["name", "exposure"],
            "properties": {
              "name": { "type": "string" },
              "exposure": { "type": "number", "minimum": -5, "maximum": 5 }
            }
          }
        }
      }
    },
    "options_signals": {
      "type": "object",
      "additionalProperties": false,
      "required": ["score", "iv_rank", "put_call_ratio", "dealer_positioning"],
      "properties": {
        "score": { "type": "number", "minimum": -1, "maximum": 1 },
        "iv_rank": { "type": "number", "minimum": 0, "maximum": 1 },
        "put_call_ratio": { "type": "number", "minimum": 0, "maximum": 10 },
        "dealer_positioning": { "type": "string", "enum": ["long_gamma", "short_gamma", "neutral"] },
        "skew_z": { "type": "number", "minimum": -6, "maximum": 6 },
        "flow_anomalies": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["tenor", "direction", "size_sigma"],
            "properties": {
              "tenor": { "type": "string", "enum": ["0dte", "weekly", "monthly", "leaps"] },
              "direction": { "type": "string", "enum": ["call_buy", "call_sell", "put_buy", "put_sell", "complex"] },
              "size_sigma": { "type": "number", "minimum": 0, "maximum": 20 }
            }
          }
        }
      }
    },
    "overall_bias": { "type": "string", "enum": ["strong_bullish", "bullish", "neutral", "bearish", "strong_bearish"] },
    "confidence": { "type": "number", "minimum": 0, "maximum": 1 },
    "conflicts": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["between", "severity", "note"],
        "properties": {
          "between": { "type": "array", "minItems": 2, "maxItems": 2, "items": { "type": "string" } },
          "severity": { "type": "number", "minimum": 0, "maximum": 1 },
          "note": { "type": "string" }
        }
      }
    }
  }
}
```

### Decision Heuristics and Confidence Scoring
- Score each pillar (`fundamental`, `technical`, `quant`, `options`) on `[-1, 1]` with robust scaling.
- Apply market regime weights (e.g., technical/options heavier in high-vol regimes).
- Penalize confidence for stale data, sparse options chain, abnormal spread/illiquidity, and high factor disagreement.
- Confidence formula (example):
  - `confidence = clip(0,1, w_data*completeness + w_regime*regime_fit + w_consensus*(1-disagreement) - w_latency*staleness)`.

### Failure Modes and Fallback
- **Incomplete fundamentals**: continue with technical/quant/options, mark `quality_flags` and reduce confidence.
- **No options chain**: set options score to neutral (`0`) and explicitly note `options_unavailable`.
- **Regime classifier unavailable**: use static default weights and flag `regime_fallback=true`.
- **Extreme outlier prints**: winsorize features, retain raw values in audit trail.

---

## 3) Recommendation & Risk Orchestrator Agent

### Responsibilities
- Combine Event Summary + Stock Analysis into an actionable recommendation.
- Enforce risk controls, position-sizing bands, and invalidation logic.
- Produce audit-ready rationale and clear no-trade decisions when confidence is insufficient.

### Required Inputs
- Event Summary object(s).
- Stock Analysis object(s).
- Portfolio constraints (max position, sector cap, gross/net exposure).
- Account profile (risk budget, turnover limits, leverage permissions).
- Execution constraints (liquidity, slippage, borrow availability, market hours).

### Output JSON Contract (Strict Schema)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://agentic-stock-trader-advisor/schemas/final-recommendation.schema.json",
  "title": "FinalRecommendation",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "recommendation_id",
    "symbol",
    "action",
    "sizing_band",
    "risk_controls",
    "rationale",
    "invalidation",
    "confidence"
  ],
  "properties": {
    "recommendation_id": { "type": "string", "pattern": "^[A-Z0-9_\\-:.]{8,64}$" },
    "symbol": { "type": "string", "pattern": "^[A-Z.]{1,10}$" },
    "action": { "type": "string", "enum": ["strong_buy", "buy", "hold", "reduce", "sell", "strong_sell", "no_trade"] },
    "sizing_band": {
      "type": "object",
      "additionalProperties": false,
      "required": ["min_pct_nav", "target_pct_nav", "max_pct_nav", "time_horizon"],
      "properties": {
        "min_pct_nav": { "type": "number", "minimum": 0, "maximum": 100 },
        "target_pct_nav": { "type": "number", "minimum": 0, "maximum": 100 },
        "max_pct_nav": { "type": "number", "minimum": 0, "maximum": 100 },
        "time_horizon": { "type": "string", "enum": ["intraday", "swing", "position", "long_term"] }
      }
    },
    "risk_controls": {
      "type": "object",
      "additionalProperties": false,
      "required": ["stop_loss", "take_profit", "max_drawdown_pct", "hedge_required"],
      "properties": {
        "stop_loss": {
          "type": "object",
          "additionalProperties": false,
          "required": ["type", "value"],
          "properties": {
            "type": { "type": "string", "enum": ["percent", "atr_multiple", "price_level", "none"] },
            "value": { "type": "number", "minimum": 0 }
          }
        },
        "take_profit": {
          "type": "object",
          "additionalProperties": false,
          "required": ["type", "value"],
          "properties": {
            "type": { "type": "string", "enum": ["percent", "rr_multiple", "price_level", "none"] },
            "value": { "type": "number", "minimum": 0 }
          }
        },
        "max_drawdown_pct": { "type": "number", "minimum": 0, "maximum": 100 },
        "hedge_required": { "type": "boolean" },
        "hedge_instrument": { "type": ["string", "null"] }
      }
    },
    "rationale": {
      "type": "array",
      "minItems": 1,
      "maxItems": 10,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["pillar", "statement", "weight"],
        "properties": {
          "pillar": { "type": "string", "enum": ["event", "fundamental", "technical", "quant", "options", "risk"] },
          "statement": { "type": "string", "minLength": 5, "maxLength": 280 },
          "weight": { "type": "number", "minimum": 0, "maximum": 1 }
        }
      }
    },
    "invalidation": {
      "type": "object",
      "additionalProperties": false,
      "required": ["conditions", "review_by_utc"],
      "properties": {
        "conditions": {
          "type": "array",
          "minItems": 1,
          "items": { "type": "string", "minLength": 5, "maxLength": 240 }
        },
        "review_by_utc": { "type": "string", "format": "date-time" }
      }
    },
    "confidence": { "type": "number", "minimum": 0, "maximum": 1 },
    "dependencies": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "event_id": { "type": ["string", "null"] },
        "analysis_id": { "type": ["string", "null"] }
      }
    }
  },
  "allOf": [
    {
      "if": { "properties": { "action": { "const": "no_trade" } } },
      "then": {
        "properties": {
          "sizing_band": {
            "properties": {
              "min_pct_nav": { "const": 0 },
              "target_pct_nav": { "const": 0 },
              "max_pct_nav": { "const": 0 }
            }
          }
        }
      }
    }
  ]
}
```

### Decision Heuristics and Confidence Scoring
- Gate recommendations by minimum confidence threshold (example: `>=0.62`).
- Convert continuous conviction to discrete actions via calibrated bands.
- Apply portfolio-aware sizing:
  - higher conviction + low correlation + high liquidity => upper sizing band.
  - event risk / crowding / high gap-risk => cap sizing and tighten controls.
- Confidence combines upstream confidence, policy compliance, execution feasibility, and risk fit.

### Failure Modes and Fallback
- **Policy violation** (exposure, concentration, leverage): return `no_trade` with explicit blocked rule.
- **Execution infeasible** (illiquid/borrow unavailable): downgrade action or switch to hedged expression.
- **Upstream contract invalid**: reject payload, emit schema error details, request regeneration.
- **Low confidence consensus**: return `hold` or `no_trade` with watchlist trigger conditions.

---

## Inter-Agent Contract Rules
- All timestamps must be UTC ISO-8601 (`YYYY-MM-DDTHH:mm:ssZ`).
- All confidence scores are bounded in `[0, 1]`.
- `additionalProperties: false` must be enforced for machine safety.
- Contract versioning should be explicit via schema `$id` and changelog tags.
- Any schema validation failure must return a structured error object with path + reason.
