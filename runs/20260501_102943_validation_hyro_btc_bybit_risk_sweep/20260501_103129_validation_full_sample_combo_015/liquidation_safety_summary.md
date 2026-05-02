# Liquidation Safety

- Trades analyzed: `83`
- Max effective leverage: `0.0501203768737556`
- Median effective leverage: `0.023110748521019322`
- Min liquidation buffer: `1993.9964896808815`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
