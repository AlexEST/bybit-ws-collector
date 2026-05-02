# Liquidation Safety

- Trades analyzed: `102`
- Max effective leverage: `0.08436470740975983`
- Median effective leverage: `0.03778428207048775`
- Min liquidation buffer: `1184.1297791255229`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
