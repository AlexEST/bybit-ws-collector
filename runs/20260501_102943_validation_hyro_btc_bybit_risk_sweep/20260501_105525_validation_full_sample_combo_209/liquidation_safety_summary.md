# Liquidation Safety

- Trades analyzed: `195`
- Max effective leverage: `0.40928427188040206`
- Median effective leverage: `0.1599579877520862`
- Min liquidation buffer: `243.12895879571263`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
