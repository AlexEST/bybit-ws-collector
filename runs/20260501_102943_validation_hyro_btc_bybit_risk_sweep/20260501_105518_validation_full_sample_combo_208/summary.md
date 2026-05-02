# validation_full_sample_combo_208

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `18.57%`
- CAGR: `2.83%`
- Sharpe: `0.865`
- Max drawdown: `-5.40%`
- Trades: `73`
- Fees total: `39.31`
- Funding total: `-241.15`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.16320441589627882`
- Median effective leverage: `0.08245575371439462`
- Min liquidation buffer: `611.5285187157737`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
