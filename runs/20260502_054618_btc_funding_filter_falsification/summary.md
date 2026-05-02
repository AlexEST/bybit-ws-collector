# Validation Summary

- Runs: `56`
- Best run: `forward_p85_15_combo_001` in `full_sample` with total return `197.70%`
- Median Sharpe: `0.684`
- Worst max drawdown: `-41.33%`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
