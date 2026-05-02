# Liquidation Safety

- Trades analyzed: `103`
- Max effective leverage: `0.054485534310362606`
- Median effective leverage: `0.017214962789380093`
- Min liquidation buffer: `1834.149533885015`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
