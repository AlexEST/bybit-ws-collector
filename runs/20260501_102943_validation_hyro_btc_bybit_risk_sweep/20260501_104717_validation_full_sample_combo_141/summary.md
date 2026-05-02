# validation_full_sample_combo_141

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `8.87%`
- CAGR: `1.40%`
- Sharpe: `0.762`
- Max drawdown: `-2.01%`
- Trades: `140`
- Fees total: `61.82`
- Funding total: `-67.49`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.15354037040015467`
- Median effective leverage: `0.07472008683529043`
- Min liquidation buffer: `650.0945080136348`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
