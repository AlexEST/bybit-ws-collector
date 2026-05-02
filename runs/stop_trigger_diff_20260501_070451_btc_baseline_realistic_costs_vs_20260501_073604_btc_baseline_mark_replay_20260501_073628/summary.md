# Stop Trigger Diff

- Matched trades: `184`
- Unmatched last-replay trades: `5`
- Unmatched mark-replay trades: `0`
- Mark stopped earlier: `1`
- Mark stopped later: `19`
- Total delta PnL (mark - last): `71961.47`
- Median delta PnL: `-129.83`
- Worst delta PnL: `-4841.54`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
