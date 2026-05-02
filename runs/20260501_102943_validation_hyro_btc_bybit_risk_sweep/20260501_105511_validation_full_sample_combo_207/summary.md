# validation_full_sample_combo_207

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `18.67%`
- CAGR: `2.85%`
- Sharpe: `0.858`
- Max drawdown: `-5.17%`
- Trades: `84`
- Fees total: `54.36`
- Funding total: `-211.63`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.19575513910241762`
- Median effective leverage: `0.10130596669732975`
- Min liquidation buffer: `509.64227192462494`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
