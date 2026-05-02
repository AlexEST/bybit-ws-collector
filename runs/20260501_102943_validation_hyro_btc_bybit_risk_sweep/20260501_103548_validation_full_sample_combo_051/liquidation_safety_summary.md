# Liquidation Safety

- Trades analyzed: `120`
- Max effective leverage: `0.07954132849694391`
- Median effective leverage: `0.030128395268974206`
- Min liquidation buffer: `1256.008068932896`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
