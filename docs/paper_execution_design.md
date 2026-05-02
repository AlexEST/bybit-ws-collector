# Paper Execution Design (Research Preparation)

This document defines the next-phase paper-mode execution design for BTCUSDT Binance USD-M Futures.
It does not implement live trading.

## 1. Data Inputs

- Trade-price klines for alpha and fill simulation.
- Mark-price klines for stop triggers and liquidation-aware risk checks.
- Funding history for periodic funding cash-flow accounting.
- Exchange metadata for tick/step precision and symbol status checks.

## 2. Signal Schedule

- Keep deterministic bar-close signal evaluation cadence.
- Freeze signal timestamp and payload before order simulation.
- Record signal id, side, entry stop level and initial risk snapshot.

## 3. Order Types

- Stop-entry orders for Donchian breakout entry logic.
- Stop-market exits for ATR/breakeven risk exits.
- End-of-session or emergency market flatten orders.
- Optional manual approval mode before order dispatch.

## 4. Position State

- Single-symbol, one-position-at-a-time state machine.
- Persistent fields: side, qty, entry price/time, active stop, funding accrual, realized/unrealized PnL.
- Reconciliation state against exchange-reported position quantity and entry price.

## 5. Risk Limits

- `max_position_notional` hard cap.
- `max_daily_loss` kill threshold on realized + unrealized PnL.
- `max_consecutive_rejects` guard for degraded execution environment.
- Optional time-based cooldown after large loss.

## 6. Stop Management

- Trigger source: mark price high/low.
- Fill model: conservative slippage add-on for stop-market exits.
- Stop amendments are monotonic (no widening without explicit operator override).
- Emergency flatten switch bypasses strategy logic.

## 7. Funding Accounting

- Funding event replay at exact funding timestamps.
- Signed cash flow by side and position notional.
- Separate funding ledger with event-level audit fields.

## 8. Exchange Reconciliation

- Poll position/account snapshots on a fixed cadence.
- Compare local vs exchange state and flag mismatches.
- Halt new entries on unresolved mismatch and allow only protective exits.

## 9. Kill Switch

- Immediate emergency flatten command.
- Automatic kill conditions:
  - daily loss breach
  - repeated order rejects
  - stale market data
  - reconciliation mismatch persistence

## 10. Logging and Audit Trail

- Immutable event log: signal, order intent, exchange response, fill, stop update, funding event, risk action.
- Snapshot config hash and runtime parameters per session.
- Persist per-order latency and slippage diagnostics.

## 11. Why Live Trading Is Not Implemented Yet

- Mark-price-aware replay is still being validated.
- Execution realism checks (stop slippage and stress envelopes) are not fully closed.
- No full exchange reconciliation loop has been validated in paper mode yet.
- Live rollout without paper evidence would be process risk, not strategy risk.

## Security and Operational Controls

- API keys should never have withdrawal permission.
- Apply IP whitelist for API keys.
- Start with dry-run mode before any paper order routing.
- Manual approval mode can be enabled for high-impact actions.
