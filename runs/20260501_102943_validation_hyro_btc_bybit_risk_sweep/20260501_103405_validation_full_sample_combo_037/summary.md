# validation_full_sample_combo_037

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.25%`
- CAGR: `0.84%`
- Sharpe: `0.768`
- Max drawdown: `-1.19%`
- Trades: `175`
- Fees total: `41.89`
- Funding total: `-39.30`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1068379473748516`
- Median effective leverage: `0.03922058492797561`
- Min liquidation buffer: `934.7970165763296`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
