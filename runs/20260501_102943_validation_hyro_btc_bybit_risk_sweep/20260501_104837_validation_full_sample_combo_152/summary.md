# validation_full_sample_combo_152

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `12.80%`
- CAGR: `1.99%`
- Sharpe: `0.886`
- Max drawdown: `-3.67%`
- Trades: `92`
- Fees total: `31.55`
- Funding total: `-156.71`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1364340401906489`
- Median effective leverage: `0.05316057656176273`
- Min liquidation buffer: `731.7549125735993`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
