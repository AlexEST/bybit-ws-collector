# Liquidation Safety

- Trades analyzed: `105`
- Max effective leverage: `0.20428703697638195`
- Median effective leverage: `0.08256739888391679`
- Min liquidation buffer: `488.30732009276346`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
