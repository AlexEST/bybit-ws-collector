# Validation Summary

- Runs: `25`
- Best run: `p85_15` in `full_sample` with total return `197.70%`
- Median Sharpe: `0.768`
- Worst max drawdown: `-33.18%`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
