# Liquidation Safety

- Trades analyzed: `106`
- Max effective leverage: `0.11519583544175475`
- Median effective leverage: `0.044333576604189226`
- Min liquidation buffer: `866.886937487961`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
