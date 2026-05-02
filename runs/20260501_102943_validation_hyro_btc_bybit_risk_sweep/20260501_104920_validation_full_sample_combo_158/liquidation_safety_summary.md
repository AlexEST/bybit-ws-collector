# Liquidation Safety

- Trades analyzed: `102`
- Max effective leverage: `0.1625664634753611`
- Median effective leverage: `0.07895756890128722`
- Min liquidation buffer: `613.9330222863351`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
