# Liquidation Safety

- Trades analyzed: `12`
- Max effective leverage: `0.9999580498362293`
- Median effective leverage: `0.9996370899281306`
- Min liquidation buffer: `98.80419519236608`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
