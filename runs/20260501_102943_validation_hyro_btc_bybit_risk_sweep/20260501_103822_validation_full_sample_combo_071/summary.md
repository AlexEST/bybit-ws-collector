# validation_full_sample_combo_071

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.38%`
- CAGR: `1.02%`
- Sharpe: `0.946`
- Max drawdown: `-1.47%`
- Trades: `106`
- Fees total: `19.59`
- Funding total: `-63.21`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.07919958797180528`
- Median effective leverage: `0.029565741138344148`
- Min liquidation buffer: `1261.4328313172484`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
