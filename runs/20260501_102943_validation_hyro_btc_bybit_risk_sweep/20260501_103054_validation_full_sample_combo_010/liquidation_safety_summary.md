# Liquidation Safety

- Trades analyzed: `116`
- Max effective leverage: `0.07025290875144366`
- Median effective leverage: `0.028903389722487266`
- Min liquidation buffer: `1422.228606405497`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
