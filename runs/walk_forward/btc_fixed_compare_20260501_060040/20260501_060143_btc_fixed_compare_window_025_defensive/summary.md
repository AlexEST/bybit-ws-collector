# btc_fixed_compare_window_025_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `26.15%`
- CAGR: `59.87%`
- Sharpe: `2.162`
- Max drawdown: `-10.93%`
- Trades: `14`
- Fees total: `1162.74`
- Funding total: `96.74`

## Liquidation Safety

- Max effective leverage: `0.9998969400000001`
- Median effective leverage: `0.9993650227228927`
- Min liquidation buffer: `98.81030706224583`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
