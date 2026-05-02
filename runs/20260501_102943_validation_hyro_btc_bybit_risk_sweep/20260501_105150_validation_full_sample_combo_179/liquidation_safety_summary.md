# Liquidation Safety

- Trades analyzed: `120`
- Max effective leverage: `0.16207421193314886`
- Median effective leverage: `0.06324325527870492`
- Min liquidation buffer: `615.801303336568`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
