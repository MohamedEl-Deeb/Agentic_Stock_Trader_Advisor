# IBKR Integration

This document defines the baseline integration contract between the advisor system and the Interactive Brokers (IBKR) stack (TWS/Gateway + API).

## 1) IBKR Interfaces

The integration layer should expose a **read-focused interface set** first, with optional execution capabilities gated behind explicit configuration.

### 1.1 Positions

**Purpose:** Retrieve current portfolio holdings and account-level position state.

**Expected coverage:**
- Account ID and account aliases (if multiple accounts are enabled).
- Instrument identifier fields (symbol, conId when available, security type, exchange, currency).
- Quantity, average cost, market value, unrealized/realized P&L when available.
- Position timestamp and source timestamp.

**Typical IBKR sources:**
- Position/account summary endpoints from IB API/TWS stream callbacks.

### 1.2 Orders

**Purpose:** Retrieve open orders and recent order lifecycle events.

**Expected coverage:**
- Open, partially filled, filled, cancelled, rejected states.
- Order metadata (order type, time in force, side, limit/stop fields, route/exchange).
- Fill metadata and execution timestamps (where provided).

**Typical IBKR sources:**
- Open orders and executions callbacks.

### 1.3 Watchlist Retrieval

**Purpose:** Fetch user-configured symbols/universe from IBKR watchlist-like sources, if accessible.

**Expected coverage:**
- Watchlist name/group metadata.
- Symbol list and instrument descriptors.
- Last update timestamp.

**Notes:**
- Watchlist access may vary based on API permissions and workspace configuration.
- If not directly available, support fallback to a local curated symbol universe.

### 1.4 Real-Time Quotes

**Purpose:** Stream or poll market data for monitored symbols.

**Expected coverage:**
- Bid/ask/last, sizes, volume, and timestamp.
- Session context (regular vs extended hours).
- Delayed/frozen/real-time market data mode indicator.

**Notes:**
- The adapter should explicitly mark quote freshness and data mode to prevent downstream misuse.

### 1.5 Options Chain

**Purpose:** Retrieve option contracts and market data for building option surfaces.

**Expected coverage:**
- Underlying identifier and spot reference.
- Expirations, strikes, right (call/put), multiplier.
- Per-contract quote fields and, when available, implied volatility/Greeks.

**Notes:**
- Chain completeness can differ by entitlement and exchange.
- Partial chains must be flagged as incomplete in normalized outputs.

### 1.6 Calendars / News (If Available)

**Purpose:** Capture event context that can affect strategy decisions.

**Potential coverage:**
- Trading calendar/session metadata (holidays, early closes, session status).
- News headlines, provider ID, publish timestamp, and related symbols.

**Notes:**
- Availability depends on IBKR subscriptions and regional entitlements.
- Missing access should degrade gracefully (no hard failure for trading core).

---

## 2) Normalized Internal Models

All IBKR adapter outputs should be transformed into stable internal models consumed by strategy and risk components.

### 2.1 `SymbolMetadata`

Represents canonical instrument identity and static attributes.

**Suggested fields:**
- `symbol` (string)
- `con_id` (string | null)
- `security_type` (enum: STK, OPT, FUT, FX, etc.)
- `primary_exchange` (string | null)
- `currency` (string)
- `multiplier` (number | null)
- `lot_size` (number | null)
- `is_tradable` (boolean)
- `source` (string, e.g., `ibkr`)
- `as_of` (timestamp)

### 2.2 `PositionSnapshot`

Represents account position state at a point in time.

**Suggested fields:**
- `account_id` (string)
- `symbol` (string)
- `con_id` (string | null)
- `quantity` (number)
- `avg_cost` (number | null)
- `mark_price` (number | null)
- `market_value` (number | null)
- `unrealized_pnl` (number | null)
- `realized_pnl` (number | null)
- `quote_ts` (timestamp | null)
- `snapshot_ts` (timestamp)
- `source` (string)

### 2.3 `OptionSurfaceSnapshot`

Represents an option surface slice for a given underlying and timestamp.

**Suggested fields:**
- `underlying_symbol` (string)
- `underlying_con_id` (string | null)
- `underlying_spot` (number | null)
- `snapshot_ts` (timestamp)
- `surface_points` (array of contracts)
  - `expiration` (date)
  - `strike` (number)
  - `right` (`C` | `P`)
  - `bid` / `ask` / `last` (number | null)
  - `iv` (number | null)
  - `delta`, `gamma`, `theta`, `vega` (number | null)
  - `volume`, `open_interest` (number | null)
  - `quote_ts` (timestamp | null)
- `is_complete` (boolean)
- `quality_flags` (array<string>)
- `source` (string)

### 2.4 `EventRecord`

Represents normalized calendar/news/system events.

**Suggested fields:**
- `event_id` (string)
- `event_type` (enum: `news`, `calendar`, `system`)
- `title` (string)
- `body` (string | null)
- `symbols` (array<string>)
- `provider` (string | null)
- `event_ts` (timestamp)
- `ingested_ts` (timestamp)
- `priority` (enum: `low`, `medium`, `high`)
- `source` (string)

---

## 3) Data Quality Checks

The integration layer must validate incoming IBKR data before publishing to internal consumers.

### 3.1 Staleness Thresholds

Define instrument-class-aware freshness rules (example defaults):
- **Real-time quotes (equities/options):** stale if older than 5 seconds during market hours.
- **Positions/account snapshots:** stale if older than 60 seconds.
- **Option surface snapshots:** stale if older than 30 seconds for actively monitored underlyings.
- **News/events:** stale threshold based on use case (e.g., 5 minutes for headline-triggered systems).

On stale detection:
- Emit `quality_flags` (e.g., `stale_quote`, `stale_surface`).
- Optionally suppress strategy actions that require fresh data.

### 3.2 Missing Field Handling

For absent or unavailable IBKR fields:
- Use explicit `null` values (never synthetic defaults like zero unless semantically valid).
- Add structured quality flags (e.g., `missing_iv`, `missing_bid`, `missing_con_id`).
- Distinguish between **unknown**, **not entitled**, and **temporarily unavailable** where possible.
- Keep payload schema stable even when fields are null.

### 3.3 Market-Hours Behavior

Data quality logic should be market-session aware:
- During regular trading hours, enforce strict freshness.
- During pre/post market, allow configurable relaxed thresholds.
- Outside trading hours, permit frozen quotes but mark status clearly.
- Use calendar/session status to avoid false stale alarms on holidays and early closes.

---

## 4) Permissions and Safety

### 4.1 Read-Only by Default

The system must start in **read-only mode** by default:
- Permit market/account data retrieval.
- Block all order placement/modification/cancellation calls.
- Log attempted execution calls as policy violations.

### 4.2 Explicit Trade Execution Flag

Order execution must require an explicit, deliberate configuration flag (for example: `IBKR_ENABLE_TRADING=true`).

**Recommended safeguards when enabled:**
- Environment-level confirmation in deployment config.
- Runtime startup warning banner indicating live execution is active.
- Account allowlist and max-order-size/risk checks before API submission.
- Full audit logging for every outbound order request.

---

## Implementation Notes

- Keep IBKR adapters isolated behind a provider interface to support paper/live switching.
- Centralize entitlement and capability detection to conditionally expose calendars/news/options enrichments.
- Prefer idempotent snapshot publication with deterministic timestamps and trace IDs for debugging.
