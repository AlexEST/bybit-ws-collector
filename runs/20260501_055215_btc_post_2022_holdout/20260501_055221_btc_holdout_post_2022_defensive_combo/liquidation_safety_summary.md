# Liquidation Safety

- Trades analyzed: `82`
- Max effective leverage: `0.9999959024579207`
- Median effective leverage: `0.9997454697190142`
- Min liquidation buffer: `98.80040975588692`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
