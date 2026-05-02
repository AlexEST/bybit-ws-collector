# Liquidation Safety

- Trades analyzed: `116`
- Max effective leverage: `0.26186057563797577`
- Median effective leverage: `0.12402626963294314`
- Min liquidation buffer: `380.68260969169626`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
