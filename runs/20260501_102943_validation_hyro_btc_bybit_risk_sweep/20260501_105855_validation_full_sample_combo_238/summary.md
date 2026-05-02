# validation_full_sample_combo_238

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `21.45%`
- CAGR: `3.24%`
- Sharpe: `0.904`
- Max drawdown: `-4.43%`
- Trades: `102`
- Fees total: `81.30`
- Funding total: `-215.37`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.24935016922236156`
- Median effective leverage: `0.12398944733294004`
- Min liquidation buffer: `399.84243887969285`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
