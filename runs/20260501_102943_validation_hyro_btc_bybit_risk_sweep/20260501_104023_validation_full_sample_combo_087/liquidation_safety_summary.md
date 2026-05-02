# Liquidation Safety

- Trades analyzed: `106`
- Max effective leverage: `0.07919958797180528`
- Median effective leverage: `0.029565741138344148`
- Min liquidation buffer: `1261.4328313172484`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
