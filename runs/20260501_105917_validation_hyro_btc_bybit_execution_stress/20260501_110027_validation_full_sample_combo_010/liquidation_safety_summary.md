# Liquidation Safety

- Trades analyzed: `175`
- Max effective leverage: `0.13611765244581941`
- Median effective leverage: `0.05080501577480369`
- Min liquidation buffer: `733.4585707522706`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
