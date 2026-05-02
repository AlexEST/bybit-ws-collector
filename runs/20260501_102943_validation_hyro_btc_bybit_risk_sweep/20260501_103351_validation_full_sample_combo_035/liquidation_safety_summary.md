# Liquidation Safety

- Trades analyzed: `120`
- Max effective leverage: `0.06419932706324187`
- Median effective leverage: `0.022176390500864597`
- Min liquidation buffer: `1556.4487258424278`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
