# Liquidation Safety

- Trades analyzed: `4`
- Max effective leverage: `0.9999905960000001`
- Median effective leverage: `0.9999504785718767`
- Min liquidation buffer: `98.8009404088436`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
