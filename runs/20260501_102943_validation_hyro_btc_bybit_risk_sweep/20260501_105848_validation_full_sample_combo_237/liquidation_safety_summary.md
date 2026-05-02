# Liquidation Safety

- Trades analyzed: `140`
- Max effective leverage: `0.34802646891852274`
- Median effective leverage: `0.1620552753372203`
- Min liquidation buffer: `286.134467147702`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
