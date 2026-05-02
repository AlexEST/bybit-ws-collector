# Liquidation Safety

- Trades analyzed: `90`
- Max effective leverage: `0.05431737137273524`
- Median effective leverage: `0.017659835648077195`
- Min liquidation buffer: `1839.8316529086546`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
