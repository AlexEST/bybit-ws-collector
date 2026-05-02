# Liquidation Safety

- Trades analyzed: `175`
- Max effective leverage: `0.13502864823810834`
- Median effective leverage: `0.05005263127503242`
- Min liquidation buffer: `739.3835821125963`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
