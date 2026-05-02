# Slippage Breakeven

- `baseline` median CAGR break-even slippage: `20.0 bps (not reached within tested grid)`.
  `baseline` median Sharpe break-even slippage: `20.0 bps (not reached within tested grid)`.
- `defensive_combo` median CAGR break-even slippage: `20.0 bps (not reached within tested grid)`.
  `defensive_combo` median Sharpe break-even slippage: `20.0 bps (not reached within tested grid)`.
- Baseline and defensive have similar slippage cushion on median CAGR break-even.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
