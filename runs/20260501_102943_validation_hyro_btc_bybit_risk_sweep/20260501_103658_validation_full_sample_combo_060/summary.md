# validation_full_sample_combo_060

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.01%`
- CAGR: `0.96%`
- Sharpe: `0.916`
- Max drawdown: `-1.59%`
- Trades: `82`
- Fees total: `12.32`
- Funding total: `-71.07`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.05719176958006401`
- Median effective leverage: `0.02414799283069441`
- Min liquidation buffer: `1747.3033377050488`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
