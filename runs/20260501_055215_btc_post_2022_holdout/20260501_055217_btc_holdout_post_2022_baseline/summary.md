# btc_holdout_post_2022_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `70.84%`
- CAGR: `17.46%`
- Sharpe: `0.835`
- Max drawdown: `-24.69%`
- Trades: `86`
- Fees total: `8689.65`
- Funding total: `-6257.41`

## Liquidation Safety

- Max effective leverage: `0.9999989228834554`
- Median effective leverage: `0.9997595278852738`
- Min liquidation buffer: `98.80010771177048`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
