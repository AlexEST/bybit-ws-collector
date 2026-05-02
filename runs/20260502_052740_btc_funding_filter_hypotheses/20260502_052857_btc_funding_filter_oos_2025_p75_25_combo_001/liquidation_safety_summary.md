# Liquidation Safety

- Trades analyzed: `11`
- Max effective leverage: `0.9974666515433789`
- Median effective leverage: `0.9896876392836171`
- Min liquidation buffer: `99.05397826109788`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
