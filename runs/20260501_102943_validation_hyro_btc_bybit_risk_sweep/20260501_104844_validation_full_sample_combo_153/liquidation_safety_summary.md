# Liquidation Safety

- Trades analyzed: `155`
- Max effective leverage: `0.23442583519732973`
- Median effective leverage: `0.1080912691013634`
- Min liquidation buffer: `425.37414408196196`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
