# Cost-Aware Ranking

- `all_costs` winner: `baseline` with score `0.1601`.
  baseline leads by `0.0039` score delta.
- `realistic_costs` winner: `baseline` with score `0.1296`.
  baseline leads by `0.0058` score delta.
- `stress_costs` winner: `baseline` with score `0.0587`.
  baseline leads by `0.0042` score delta.

Penalty increases when CAGR profile collapses outside 0 bps slippage, so this ranking explicitly rewards robustness under realistic execution costs.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
