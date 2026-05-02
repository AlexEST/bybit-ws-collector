# Liquidation Safety

- Trades analyzed: `189`
- Max effective leverage: `0.9999987518528725`
- Median effective leverage: `0.9998816459296117`
- Min liquidation buffer: `98.80012481486854`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
