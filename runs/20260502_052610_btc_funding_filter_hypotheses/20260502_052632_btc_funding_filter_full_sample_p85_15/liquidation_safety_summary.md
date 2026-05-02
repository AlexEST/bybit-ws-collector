# Liquidation Safety

- Trades analyzed: `154`
- Max effective leverage: `0.999965595928393`
- Median effective leverage: `0.9978065544635347`
- Min liquidation buffer: `98.80344052552879`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
