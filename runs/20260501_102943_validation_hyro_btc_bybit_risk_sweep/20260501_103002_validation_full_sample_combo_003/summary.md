# validation_full_sample_combo_003

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.46%`
- CAGR: `0.88%`
- Sharpe: `0.985`
- Max drawdown: `-1.23%`
- Trades: `120`
- Fees total: `16.92`
- Funding total: `-48.97`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.06419932706324187`
- Median effective leverage: `0.022176390500864597`
- Min liquidation buffer: `1556.4487258424278`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
