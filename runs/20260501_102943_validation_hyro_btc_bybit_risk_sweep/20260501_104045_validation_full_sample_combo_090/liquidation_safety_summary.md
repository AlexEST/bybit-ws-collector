# Liquidation Safety

- Trades analyzed: `116`
- Max effective leverage: `0.08727074612278692`
- Median effective leverage: `0.03867451731531762`
- Min liquidation buffer: `1144.6593451155265`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
