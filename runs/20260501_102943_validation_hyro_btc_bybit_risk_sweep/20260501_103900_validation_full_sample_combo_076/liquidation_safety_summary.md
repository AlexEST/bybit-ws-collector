# Liquidation Safety

- Trades analyzed: `82`
- Max effective leverage: `0.05719176958006401`
- Median effective leverage: `0.02414799283069441`
- Min liquidation buffer: `1747.3033377050488`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
