# Liquidation Safety

- Trades analyzed: `195`
- Max effective leverage: `0.1077665272489264`
- Median effective leverage: `0.039001761018960225`
- Min liquidation buffer: `926.7319149721995`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
