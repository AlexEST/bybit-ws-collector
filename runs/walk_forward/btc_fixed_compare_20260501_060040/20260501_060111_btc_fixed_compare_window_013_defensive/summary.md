# btc_fixed_compare_window_013_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-23.51%`
- CAGR: `-41.81%`
- Sharpe: `-2.115`
- Max drawdown: `-26.82%`
- Trades: `17`
- Fees total: `1200.10`
- Funding total: `-393.30`

## Liquidation Safety

- Max effective leverage: `0.9999956288178169`
- Median effective leverage: `0.9998850968503263`
- Min liquidation buffer: `98.80043712012903`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
