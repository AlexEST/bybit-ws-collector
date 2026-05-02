# Liquidation Safety

- Trades analyzed: `140`
- Max effective leverage: `0.22575566384527154`
- Median effective leverage: `0.10784700078201964`
- Min liquidation buffer: `441.7567714790005`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
