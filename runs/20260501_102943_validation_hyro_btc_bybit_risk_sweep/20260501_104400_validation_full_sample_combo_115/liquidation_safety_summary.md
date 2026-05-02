# Liquidation Safety

- Trades analyzed: `120`
- Max effective leverage: `0.11282355120140201`
- Median effective leverage: `0.04357431750193132`
- Min liquidation buffer: `885.1397662558004`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
