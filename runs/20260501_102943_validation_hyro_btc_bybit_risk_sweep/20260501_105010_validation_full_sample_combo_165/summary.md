# validation_full_sample_combo_165

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `15.04%`
- CAGR: `2.32%`
- Sharpe: `0.789`
- Max drawdown: `-3.34%`
- Trades: `175`
- Fees total: `118.55`
- Funding total: `-112.70`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.27415410722355904`
- Median effective leverage: `0.10609256817206515`
- Min liquidation buffer: `363.5583507419605`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
