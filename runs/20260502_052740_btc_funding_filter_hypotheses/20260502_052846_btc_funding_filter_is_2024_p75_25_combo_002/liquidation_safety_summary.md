# Liquidation Safety

- Trades analyzed: `15`
- Max effective leverage: `0.9985132688400268`
- Median effective leverage: `0.9936689780117461`
- Min liquidation buffer: `98.94889448206335`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
