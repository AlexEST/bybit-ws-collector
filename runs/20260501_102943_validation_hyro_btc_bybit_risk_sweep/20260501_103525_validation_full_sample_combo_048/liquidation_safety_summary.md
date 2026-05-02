# Liquidation Safety

- Trades analyzed: `71`
- Max effective leverage: `0.04217088`
- Median effective leverage: `0.017346320431219593`
- Min liquidation buffer: `2370.104558975293`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
