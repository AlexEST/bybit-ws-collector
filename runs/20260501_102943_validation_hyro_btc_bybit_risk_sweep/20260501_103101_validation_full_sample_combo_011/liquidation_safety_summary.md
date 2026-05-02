# Liquidation Safety

- Trades analyzed: `93`
- Max effective leverage: `0.05238321297494576`
- Median effective leverage: `0.02378492473066969`
- Min liquidation buffer: `1907.8085224025635`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
