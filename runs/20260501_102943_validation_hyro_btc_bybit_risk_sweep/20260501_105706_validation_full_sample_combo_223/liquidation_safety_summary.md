# Liquidation Safety

- Trades analyzed: `84`
- Max effective leverage: `0.19575513910241762`
- Median effective leverage: `0.10130596669732975`
- Min liquidation buffer: `509.64227192462494`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
