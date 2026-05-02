# Liquidation Safety

- Trades analyzed: `105`
- Max effective leverage: `0.1371091232730732`
- Median effective leverage: `0.05047613175188028`
- Min liquidation buffer: `728.1460683928021`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
