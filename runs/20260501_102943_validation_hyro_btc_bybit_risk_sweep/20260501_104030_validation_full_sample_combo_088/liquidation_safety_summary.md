# Liquidation Safety

- Trades analyzed: `92`
- Max effective leverage: `0.06650181287672487`
- Median effective leverage: `0.022732103698317435`
- Min liquidation buffer: `1502.5184051714664`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
