# Liquidation Safety

- Trades analyzed: `146`
- Max effective leverage: `0.3077735888459841`
- Median effective leverage: `0.12166106867312329`
- Min liquidation buffer: `323.71416945474795`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
