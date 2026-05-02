# Liquidation Safety

- Trades analyzed: `195`
- Max effective leverage: `0.13627273599326176`
- Median effective leverage: `0.04967533494209888`
- Min liquidation buffer: `732.6225014058914`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
