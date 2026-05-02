# Liquidation Safety

- Trades analyzed: `92`
- Max effective leverage: `0.1364340401906489`
- Median effective leverage: `0.05316057656176273`
- Min liquidation buffer: `731.7549125735993`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
