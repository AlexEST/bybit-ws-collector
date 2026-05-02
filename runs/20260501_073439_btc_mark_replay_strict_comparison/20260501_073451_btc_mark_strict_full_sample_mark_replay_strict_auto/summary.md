# btc_mark_strict_full_sample_mark_replay_strict_auto

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `241.28%`
- CAGR: `20.30%`
- Sharpe: `0.779`
- Max drawdown: `-31.76%`
- Trades: `184`
- Fees total: `39115.08`
- Funding total: `-47120.14`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-09-01T00:00:00+00:00`
- Effective start: `2019-12-23T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999998008807282`
- Median effective leverage: `0.9999151839540056`
- Min liquidation buffer: `98.80001991193114`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
