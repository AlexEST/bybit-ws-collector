# validation_full_sample_combo_216

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `20.02%`
- CAGR: `3.04%`
- Sharpe: `0.882`
- Max drawdown: `-5.58%`
- Trades: `92`
- Fees total: `51.32`
- Funding total: `-255.77`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.2037618732628771`
- Median effective leverage: `0.08287782877934674`
- Min liquidation buffer: `489.5689470983028`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
