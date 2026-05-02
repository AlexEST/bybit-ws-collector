# validation_full_sample_combo_009

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.60%`
- CAGR: `0.74%`
- Sharpe: `0.524`
- Max drawdown: `-1.95%`
- Trades: `175`
- Fees total: `54.17`
- Funding total: `-51.42`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1359030088020505`
- Median effective leverage: `0.05079259268442375`
- Min liquidation buffer: `734.6188820208902`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
