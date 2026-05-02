# validation_full_sample_combo_011

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `3.79%`
- CAGR: `0.61%`
- Sharpe: `0.430`
- Max drawdown: `-2.19%`
- Trades: `175`
- Fees total: `53.71`
- Funding total: `-51.30`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1363004076246211`
- Median effective leverage: `0.04986043044915003`
- Min liquidation buffer: `732.4735211783486`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
