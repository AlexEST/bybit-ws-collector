# Liquidation Safety

- Trades analyzed: `116`
- Max effective leverage: `0.17465615982423185`
- Median effective leverage: `0.08056839731673632`
- Min liquidation buffer: `571.3535251698919`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
