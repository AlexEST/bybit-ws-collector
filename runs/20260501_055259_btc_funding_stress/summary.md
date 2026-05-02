# Funding Stress

- `baseline`: funding `hurts` relative to a zero-funding assumption by `84.51%` of total return.
- `baseline` sensitivity from 1.0x to 2.0x funding multiplier: `-66.37%` total return delta.
- `defensive_combo`: funding `hurts` relative to a zero-funding assumption by `53.33%` of total return.
- `defensive_combo` sensitivity from 1.0x to 2.0x funding multiplier: `-45.06%` total return delta.

Funding multiplier changes only funding cash flows. Signals, regime state, breakout timing and stop logic stay unchanged.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
