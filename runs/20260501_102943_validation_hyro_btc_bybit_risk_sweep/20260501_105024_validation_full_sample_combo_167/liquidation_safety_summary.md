# Liquidation Safety

- Trades analyzed: `106`
- Max effective leverage: `0.16430539121195156`
- Median effective leverage: `0.06379797746669165`
- Min liquidation buffer: `607.4227558473808`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
