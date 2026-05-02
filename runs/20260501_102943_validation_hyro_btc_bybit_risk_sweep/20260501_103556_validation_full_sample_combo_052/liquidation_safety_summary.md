# Liquidation Safety

- Trades analyzed: `105`
- Max effective leverage: `0.06691231278522226`
- Median effective leverage: `0.02209045999224397`
- Min liquidation buffer: `1493.293252997903`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
