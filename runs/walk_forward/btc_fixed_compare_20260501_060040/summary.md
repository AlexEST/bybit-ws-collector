# Fixed Rolling WFO Comparison

- Defensive wins: `10` of `25` windows. Baseline wins: `10`. Ties: `5`.
- Defensive total OOS return: `583.17%` vs baseline `648.95%`.
- Defensive OOS Sharpe: `0.694` vs baseline `0.690`.
- Defensive OOS max drawdown: `-50.45%` vs baseline `-48.35%`.
The result looks uneven across rolling windows and may depend on a smaller subset of windows.

This comparison does not optimize any parameters. Each window is a fixed out-of-sample test of the frozen baseline and frozen defensive configs.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
