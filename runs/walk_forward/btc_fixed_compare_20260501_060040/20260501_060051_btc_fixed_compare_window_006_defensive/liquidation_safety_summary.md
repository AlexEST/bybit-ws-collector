# Liquidation Safety

- Trades analyzed: `13`
- Max effective leverage: `0.9999932399999999`
- Median effective leverage: `0.9997658743804073`
- Min liquidation buffer: `98.8006760045698`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
