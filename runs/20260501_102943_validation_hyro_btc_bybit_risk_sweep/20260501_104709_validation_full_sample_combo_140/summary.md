# validation_full_sample_combo_140

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `8.83%`
- CAGR: `1.40%`
- Sharpe: `0.903`
- Max drawdown: `-2.29%`
- Trades: `82`
- Fees total: `18.86`
- Funding total: `-105.99`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.07801322842659494`
- Median effective leverage: `0.036834299954396216`
- Min liquidation buffer: `1280.6338891601324`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
