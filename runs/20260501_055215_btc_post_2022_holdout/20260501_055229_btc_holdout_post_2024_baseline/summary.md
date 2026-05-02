# btc_holdout_post_2024_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `19.57%`
- CAGR: `14.42%`
- Sharpe: `0.967`
- Max drawdown: `-10.93%`
- Trades: `19`
- Fees total: `1571.75`
- Funding total: `-41.99`

## Liquidation Safety

- Max effective leverage: `0.9998823104429455`
- Median effective leverage: `0.9995535228785613`
- Min liquidation buffer: `98.81177034095165`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
