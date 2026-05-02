# btc_holdout_post_2022_defensive_combo

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `88.08%`
- CAGR: `20.90%`
- Sharpe: `0.977`
- Max drawdown: `-22.01%`
- Trades: `82`
- Fees total: `8841.97`
- Funding total: `-6381.72`

## Liquidation Safety

- Max effective leverage: `0.9999959024579207`
- Median effective leverage: `0.9997454697190142`
- Min liquidation buffer: `98.80040975588692`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
