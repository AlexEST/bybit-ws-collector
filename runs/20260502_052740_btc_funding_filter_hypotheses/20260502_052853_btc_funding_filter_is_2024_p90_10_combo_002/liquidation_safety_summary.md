# Liquidation Safety

- Trades analyzed: `17`
- Max effective leverage: `0.9997347656433797`
- Median effective leverage: `0.9967998276067788`
- Min liquidation buffer: `98.82653047245482`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
