# validation_full_sample_combo_043

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.95%`
- CAGR: `0.79%`
- Sharpe: `0.959`
- Max drawdown: `-1.23%`
- Trades: `93`
- Fees total: `13.23`
- Funding total: `-45.81`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.05238321297494576`
- Median effective leverage: `0.02378492473066969`
- Min liquidation buffer: `1907.8085224025635`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
