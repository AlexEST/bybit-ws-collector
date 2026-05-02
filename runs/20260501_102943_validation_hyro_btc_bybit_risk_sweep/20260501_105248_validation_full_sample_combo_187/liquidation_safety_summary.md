# Liquidation Safety

- Trades analyzed: `94`
- Max effective leverage: `0.13731963519301082`
- Median effective leverage: `0.06930193631745377`
- Min liquidation buffer: `727.0279759878775`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
