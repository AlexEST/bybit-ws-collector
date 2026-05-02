# Liquidation Safety

- Trades analyzed: `84`
- Max effective leverage: `0.09119409438068325`
- Median effective leverage: `0.04313149648355824`
- Min liquidation buffer: `1095.3622355166676`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
