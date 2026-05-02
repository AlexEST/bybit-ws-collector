# validation_full_sample_combo_236

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `19.33%`
- CAGR: `2.94%`
- Sharpe: `0.871`
- Max drawdown: `-5.37%`
- Trades: `82`
- Fees total: `46.08`
- Funding total: `-250.37`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.17432929620242446`
- Median effective leverage: `0.08836424710651024`
- Min liquidation buffer: `572.4270505210085`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
