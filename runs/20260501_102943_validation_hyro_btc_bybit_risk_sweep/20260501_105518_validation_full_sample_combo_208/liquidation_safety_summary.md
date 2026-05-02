# Liquidation Safety

- Trades analyzed: `73`
- Max effective leverage: `0.16320441589627882`
- Median effective leverage: `0.08245575371439462`
- Min liquidation buffer: `611.5285187157737`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
