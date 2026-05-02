# validation_full_sample_combo_081

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `8.09%`
- CAGR: `1.28%`
- Sharpe: `0.868`
- Max drawdown: `-1.49%`
- Trades: `195`
- Fees total: `60.64`
- Funding total: `-52.89`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.13627273599326176`
- Median effective leverage: `0.04967533494209888`
- Min liquidation buffer: `732.6225014058914`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
