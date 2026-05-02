# validation_full_sample_combo_007

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.55%`
- CAGR: `0.89%`
- Sharpe: `0.627`
- Max drawdown: `-1.72%`
- Trades: `175`
- Fees total: `54.37`
- Funding total: `-52.21`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.13562023488564698`
- Median effective leverage: `0.05052504689038416`
- Min liquidation buffer: `736.1530954604123`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
