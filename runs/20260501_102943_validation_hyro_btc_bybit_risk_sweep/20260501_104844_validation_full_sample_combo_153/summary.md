# validation_full_sample_combo_153

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `12.85%`
- CAGR: `2.00%`
- Sharpe: `0.726`
- Max drawdown: `-2.86%`
- Trades: `155`
- Fees total: `103.78`
- Funding total: `-105.23`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.23442583519732973`
- Median effective leverage: `0.1080912691013634`
- Min liquidation buffer: `425.37414408196196`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
