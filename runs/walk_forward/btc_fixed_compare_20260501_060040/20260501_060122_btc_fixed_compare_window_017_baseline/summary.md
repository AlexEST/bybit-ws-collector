# btc_fixed_compare_window_017_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `22.57%`
- CAGR: `50.50%`
- Sharpe: `1.785`
- Max drawdown: `-11.82%`
- Trades: `19`
- Fees total: `1571.29`
- Funding total: `-1746.43`

## Liquidation Safety

- Max effective leverage: `0.9999708443416678`
- Median effective leverage: `0.999771927218253`
- Min liquidation buffer: `98.80291565084093`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
