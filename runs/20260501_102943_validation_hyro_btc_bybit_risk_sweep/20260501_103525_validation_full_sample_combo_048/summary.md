# validation_full_sample_combo_048

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.12%`
- CAGR: `0.66%`
- Sharpe: `0.843`
- Max drawdown: `-1.27%`
- Trades: `71`
- Fees total: `7.66`
- Funding total: `-53.04`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.04217088`
- Median effective leverage: `0.017346320431219593`
- Min liquidation buffer: `2370.104558975293`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
