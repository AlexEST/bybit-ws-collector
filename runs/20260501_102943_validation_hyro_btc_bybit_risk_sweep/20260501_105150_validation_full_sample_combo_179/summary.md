# validation_full_sample_combo_179

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `14.14%`
- CAGR: `2.19%`
- Sharpe: `0.923`
- Max drawdown: `-3.12%`
- Trades: `120`
- Fees total: `49.86`
- Funding total: `-141.47`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.16207421193314886`
- Median effective leverage: `0.06324325527870492`
- Min liquidation buffer: `615.801303336568`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
