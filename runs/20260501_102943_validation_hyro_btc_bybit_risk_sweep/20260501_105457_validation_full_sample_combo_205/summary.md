# validation_full_sample_combo_205

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `18.95%`
- CAGR: `2.89%`
- Sharpe: `0.722`
- Max drawdown: `-4.29%`
- Trades: `140`
- Fees total: `141.99`
- Funding total: `-156.43`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.34802646891852274`
- Median effective leverage: `0.1620552753372203`
- Min liquidation buffer: `286.134467147702`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
