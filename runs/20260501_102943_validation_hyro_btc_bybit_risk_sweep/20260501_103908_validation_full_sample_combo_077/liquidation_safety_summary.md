# Liquidation Safety

- Trades analyzed: `140`
- Max effective leverage: `0.11142799000920961`
- Median effective leverage: `0.050821730746740415`
- Min liquidation buffer: `896.2405801606483`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
