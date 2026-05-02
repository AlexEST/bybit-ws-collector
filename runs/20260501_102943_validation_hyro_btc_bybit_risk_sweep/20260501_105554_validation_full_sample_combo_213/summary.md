# validation_full_sample_combo_213

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `23.06%`
- CAGR: `3.46%`
- Sharpe: `0.781`
- Max drawdown: `-4.88%`
- Trades: `175`
- Fees total: `186.21`
- Funding total: `-175.33`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.40988270963889284`
- Median effective leverage: `0.16063574353280546`
- Min liquidation buffer: `242.77223314957618`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
