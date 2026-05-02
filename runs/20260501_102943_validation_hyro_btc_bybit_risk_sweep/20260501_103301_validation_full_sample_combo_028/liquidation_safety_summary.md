# Liquidation Safety

- Trades analyzed: `80`
- Max effective leverage: `0.04616956650511266`
- Median effective leverage: `0.018296066903486376`
- Min liquidation buffer: `2164.728934787082`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
