# Liquidation Safety

- Trades analyzed: `94`
- Max effective leverage: `0.2108974917180037`
- Median effective leverage: `0.10152808499736772`
- Min liquidation buffer: `472.96400823634497`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
