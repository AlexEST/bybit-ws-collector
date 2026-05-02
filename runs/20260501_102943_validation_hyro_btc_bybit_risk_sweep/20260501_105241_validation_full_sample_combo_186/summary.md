# validation_full_sample_combo_186

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `12.58%`
- CAGR: `1.96%`
- Sharpe: `0.808`
- Max drawdown: `-3.06%`
- Trades: `116`
- Fees total: `59.76`
- Funding total: `-140.72`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.17465615982423185`
- Median effective leverage: `0.08056839731673632`
- Min liquidation buffer: `571.3535251698919`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
