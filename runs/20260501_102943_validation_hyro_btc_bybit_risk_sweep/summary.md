# Validation Summary

- Runs: `240`
- Best run: `combo_225` in `full_sample` with total return `26.75%`
- Median Sharpe: `0.879`
- Worst max drawdown: `-6.04%`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
