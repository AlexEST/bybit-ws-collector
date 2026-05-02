# validation_full_sample_combo_077

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.21%`
- CAGR: `0.99%`
- Sharpe: `0.775`
- Max drawdown: `-1.40%`
- Trades: `140`
- Fees total: `42.46`
- Funding total: `-46.99`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.11142799000920961`
- Median effective leverage: `0.050821730746740415`
- Min liquidation buffer: `896.2405801606483`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
