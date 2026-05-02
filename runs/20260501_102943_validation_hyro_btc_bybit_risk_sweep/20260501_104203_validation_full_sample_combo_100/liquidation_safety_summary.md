# Liquidation Safety

- Trades analyzed: `105`
- Max effective leverage: `0.09394723567712096`
- Median effective leverage: `0.034807636087600895`
- Min liquidation buffer: `1063.2272743019416`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
