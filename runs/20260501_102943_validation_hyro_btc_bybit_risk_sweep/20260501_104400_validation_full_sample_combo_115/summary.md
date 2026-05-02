# validation_full_sample_combo_115

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `9.03%`
- CAGR: `1.43%`
- Sharpe: `0.891`
- Max drawdown: `-2.20%`
- Trades: `120`
- Fees total: `32.72`
- Funding total: `-93.26`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.11282355120140201`
- Median effective leverage: `0.04357431750193132`
- Min liquidation buffer: `885.1397662558004`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
