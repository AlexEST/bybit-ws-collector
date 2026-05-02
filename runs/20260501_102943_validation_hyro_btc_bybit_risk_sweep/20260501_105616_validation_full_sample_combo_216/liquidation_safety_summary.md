# Liquidation Safety

- Trades analyzed: `92`
- Max effective leverage: `0.2037618732628771`
- Median effective leverage: `0.08287782877934674`
- Min liquidation buffer: `489.5689470983028`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
