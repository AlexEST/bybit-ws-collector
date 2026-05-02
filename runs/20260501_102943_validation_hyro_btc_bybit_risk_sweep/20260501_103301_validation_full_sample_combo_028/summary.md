# validation_full_sample_combo_028

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.36%`
- CAGR: `0.70%`
- Sharpe: `0.868`
- Max drawdown: `-1.26%`
- Trades: `80`
- Fees total: `8.93`
- Funding total: `-55.50`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.04616956650511266`
- Median effective leverage: `0.018296066903486376`
- Min liquidation buffer: `2164.728934787082`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
