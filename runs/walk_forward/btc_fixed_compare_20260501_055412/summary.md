# Fixed Rolling WFO Comparison

- Defensive wins: `0` of `25` windows. Baseline wins: `0`. Ties: `25`.
- Defensive total OOS return: `0.00%` vs baseline `0.00%`.
- Defensive OOS Sharpe: `nan` vs baseline `nan`.
- Defensive OOS max drawdown: `0.00%` vs baseline `0.00%`.
The result looks uneven across rolling windows and may depend on a smaller subset of windows.

This comparison does not optimize any parameters. Each window is a fixed out-of-sample test of the frozen baseline and frozen defensive configs.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
