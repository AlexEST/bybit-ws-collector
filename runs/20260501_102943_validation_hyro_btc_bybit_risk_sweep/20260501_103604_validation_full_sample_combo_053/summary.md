# validation_full_sample_combo_053

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `7.00%`
- CAGR: `1.11%`
- Sharpe: `0.791`
- Max drawdown: `-1.56%`
- Trades: `175`
- Fees total: `54.71`
- Funding total: `-52.33`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.13502864823810834`
- Median effective leverage: `0.05005263127503242`
- Min liquidation buffer: `739.3835821125963`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
