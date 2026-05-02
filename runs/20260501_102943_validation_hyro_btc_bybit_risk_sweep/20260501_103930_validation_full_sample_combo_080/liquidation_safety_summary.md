# Liquidation Safety

- Trades analyzed: `73`
- Max effective leverage: `0.053193581924095804`
- Median effective leverage: `0.024251804143092155`
- Min liquidation buffer: `1878.7260433842239`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
