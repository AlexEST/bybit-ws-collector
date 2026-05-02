# btc_fixed_compare_window_008_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.38%`
- CAGR: `8.95%`
- Sharpe: `0.417`
- Max drawdown: `-16.84%`
- Trades: `15`
- Fees total: `1207.34`
- Funding total: `-2739.11`

## Liquidation Safety

- Max effective leverage: `0.999962376700092`
- Median effective leverage: `0.9997668490710006`
- Min liquidation buffer: `98.80376247154739`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
