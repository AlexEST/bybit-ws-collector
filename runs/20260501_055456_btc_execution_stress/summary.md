# Execution Stress

- Defensive beats baseline in `2` of `20` fee/slippage cells.
- Using a pragmatic cutoff of CAGR > 0, Sharpe >= 0.75, Profit Factor > 1.0, the strategy remains attractive up to fee `4.0` bps and slippage `0.0` bps for `defensive_combo`.

Higher slippage shifts entry and stop execution against the strategy without changing alpha signals, so this matrix is a direct execution-realism check rather than a re-optimization step.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
