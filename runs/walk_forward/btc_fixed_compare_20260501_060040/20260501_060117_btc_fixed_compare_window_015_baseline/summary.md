# btc_fixed_compare_window_015_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `12.65%`
- CAGR: `26.71%`
- Sharpe: `1.105`
- Max drawdown: `-12.83%`
- Trades: `11`
- Fees total: `984.40`
- Funding total: `-691.42`

## Liquidation Safety

- Max effective leverage: `0.9999948443832019`
- Median effective leverage: `0.9999482340077525`
- Min liquidation buffer: `98.80051556433786`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
