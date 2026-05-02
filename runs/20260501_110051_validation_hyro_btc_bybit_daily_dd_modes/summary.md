# Validation Summary

- Runs: `2`
- Best run: `combo_001` in `full_sample` with total return `7.00%`
- Median Sharpe: `0.791`
- Worst max drawdown: `-1.56%`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
