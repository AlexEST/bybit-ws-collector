# Liquidation Safety

- Trades analyzed: `130`
- Max effective leverage: `0.1418285175043177`
- Median effective leverage: `0.054566325755607256`
- Min liquidation buffer: `703.876819243744`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
