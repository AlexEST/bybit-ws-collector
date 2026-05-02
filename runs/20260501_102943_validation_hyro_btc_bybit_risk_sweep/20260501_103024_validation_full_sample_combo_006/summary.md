# validation_full_sample_combo_006

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.12%`
- CAGR: `0.82%`
- Sharpe: `0.892`
- Max drawdown: `-1.11%`
- Trades: `130`
- Fees total: `23.28`
- Funding total: `-50.85`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.0804233565237662`
- Median effective leverage: `0.028971895340132805`
- Min liquidation buffer: `1242.219876046191`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
