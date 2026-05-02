# Liquidation Safety

- Trades analyzed: `146`
- Max effective leverage: `0.1427523588337858`
- Median effective leverage: `0.05379518759169784`
- Min liquidation buffer: `699.3138185943067`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
