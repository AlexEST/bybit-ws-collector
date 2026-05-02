# validation_full_sample_combo_075

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.41%`
- CAGR: `1.02%`
- Sharpe: `0.971`
- Max drawdown: `-1.37%`
- Trades: `94`
- Fees total: `16.94`
- Funding total: `-60.93`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.06885111700039266`
- Median effective leverage: `0.030091537490086105`
- Min liquidation buffer: `1451.2092615582358`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
