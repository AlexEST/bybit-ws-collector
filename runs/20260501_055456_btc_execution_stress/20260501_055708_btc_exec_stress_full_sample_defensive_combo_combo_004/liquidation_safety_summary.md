# Liquidation Safety

- Trades analyzed: `178`
- Max effective leverage: `0.9999982992523185`
- Median effective leverage: `0.9998694132479866`
- Min liquidation buffer: `98.8001700750574`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
