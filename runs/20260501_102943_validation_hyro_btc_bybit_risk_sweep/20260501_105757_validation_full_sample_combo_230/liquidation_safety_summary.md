# Liquidation Safety

- Trades analyzed: `130`
- Max effective leverage: `0.30566970902250085`
- Median effective leverage: `0.12091645884188393`
- Min liquidation buffer: `325.95050607987736`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
