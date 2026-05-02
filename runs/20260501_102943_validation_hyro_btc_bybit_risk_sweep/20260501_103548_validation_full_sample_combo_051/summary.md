# validation_full_sample_combo_051

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.48%`
- CAGR: `1.03%`
- Sharpe: `0.925`
- Max drawdown: `-1.50%`
- Trades: `120`
- Fees total: `22.17`
- Funding total: `-63.92`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.07954132849694391`
- Median effective leverage: `0.030128395268974206`
- Min liquidation buffer: `1256.008068932896`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
