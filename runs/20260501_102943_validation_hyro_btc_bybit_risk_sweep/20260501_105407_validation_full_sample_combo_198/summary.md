# validation_full_sample_combo_198

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `23.72%`
- CAGR: `3.55%`
- Sharpe: `0.916`
- Max drawdown: `-4.63%`
- Trades: `130`
- Fees total: `108.44`
- Funding total: `-234.91`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.30566970902250085`
- Median effective leverage: `0.12091645884188393`
- Min liquidation buffer: `325.95050607987736`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
