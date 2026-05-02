# Liquidation Safety

- Trades analyzed: `195`
- Max effective leverage: `0.2714639107473263`
- Median effective leverage: `0.10494193409625913`
- Min liquidation buffer: `367.1730913796427`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
