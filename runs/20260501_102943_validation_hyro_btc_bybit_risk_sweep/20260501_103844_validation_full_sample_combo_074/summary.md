# validation_full_sample_combo_074

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.31%`
- CAGR: `1.01%`
- Sharpe: `0.855`
- Max drawdown: `-1.42%`
- Trades: `116`
- Fees total: `27.36`
- Funding total: `-66.67`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.08727074612278692`
- Median effective leverage: `0.03867451731531762`
- Min liquidation buffer: `1144.6593451155265`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
