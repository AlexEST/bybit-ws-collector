# validation_full_sample_combo_101

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `10.30%`
- CAGR: `1.62%`
- Sharpe: `0.803`
- Max drawdown: `-2.26%`
- Trades: `175`
- Fees total: `79.45`
- Funding total: `-74.63`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1913983039949627`
- Median effective leverage: `0.07321567610046807`
- Min liquidation buffer: `521.2706693463273`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
