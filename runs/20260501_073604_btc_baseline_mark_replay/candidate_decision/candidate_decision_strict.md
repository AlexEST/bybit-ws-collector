# Candidate Decision

- Status: `paper_candidate_with_caution`
- Candidate status before strict coverage rule: `paper_candidate`
- Candidate status after strict coverage rule: `paper_candidate_with_caution`
- Strict mark coverage required: `True`
- Strict mark coverage passed: `False`
- Mark fallback bars: `634.0`

## Gate Checks

- `realistic_costs_cagr_positive`: `True`
- `realistic_costs_sharpe_above_0_5`: `True`
- `max_drawdown_better_than_minus_50pct`: `True`
- `mark_replay_return_reduction_within_30pct`: `True`
- `slippage_10bps_not_catastrophic`: `True`
- `no_liquidation_touches_approx`: `True`
- `slippage_breakeven_at_least_10bps`: `True`

All checks passed.

This framework remains research and paper-preparation only. It does not implement live trading.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
