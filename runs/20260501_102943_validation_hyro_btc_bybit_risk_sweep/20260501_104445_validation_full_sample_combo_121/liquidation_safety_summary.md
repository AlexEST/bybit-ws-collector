# Liquidation Safety

- Trades analyzed: `155`
- Max effective leverage: `0.16213807191422525`
- Median effective leverage: `0.07448040008693008`
- Min liquidation buffer: `615.5582901374471`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
