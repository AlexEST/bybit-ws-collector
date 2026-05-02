# Liquidation Safety

- Trades analyzed: `155`
- Max effective leverage: `0.11710368179161441`
- Median effective leverage: `0.05093442064913492`
- Min liquidation buffer: `852.7441157618737`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
