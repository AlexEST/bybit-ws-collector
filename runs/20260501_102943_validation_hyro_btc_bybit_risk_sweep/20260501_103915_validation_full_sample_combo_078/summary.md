# validation_full_sample_combo_078

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.67%`
- CAGR: `1.06%`
- Sharpe: `0.933`
- Max drawdown: `-1.35%`
- Trades: `102`
- Fees total: `23.69`
- Funding total: `-65.29`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.08436470740975983`
- Median effective leverage: `0.03778428207048775`
- Min liquidation buffer: `1184.1297791255229`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
