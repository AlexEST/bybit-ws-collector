# btc_fixed_compare_window_013_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-21.91%`
- CAGR: `-39.32%`
- Sharpe: `-1.852`
- Max drawdown: `-25.29%`
- Trades: `17`
- Fees total: `1223.76`
- Funding total: `-419.03`

## Liquidation Safety

- Max effective leverage: `0.9999956288178169`
- Median effective leverage: `0.9999188814755527`
- Min liquidation buffer: `98.80043712012903`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
