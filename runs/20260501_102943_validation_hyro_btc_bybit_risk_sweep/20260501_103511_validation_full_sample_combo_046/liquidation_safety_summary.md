# Liquidation Safety

- Trades analyzed: `102`
- Max effective leverage: `0.06428798936137185`
- Median effective leverage: `0.02898239597829656`
- Min liquidation buffer: `1554.3005062903103`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
