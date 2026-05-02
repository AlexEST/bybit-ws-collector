# Liquidation Safety

- Trades analyzed: `140`
- Max effective leverage: `0.15354037040015467`
- Median effective leverage: `0.07472008683529043`
- Min liquidation buffer: `650.0945080136348`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
