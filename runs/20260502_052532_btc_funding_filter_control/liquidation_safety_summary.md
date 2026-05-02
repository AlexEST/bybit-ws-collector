# Liquidation Safety

- Trades analyzed: `173`
- Max effective leverage: `0.9999867853417487`
- Median effective leverage: `0.996895199225691`
- Min liquidation buffer: `98.80132148328808`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
