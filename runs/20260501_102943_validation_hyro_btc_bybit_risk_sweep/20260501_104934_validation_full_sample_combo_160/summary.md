# validation_full_sample_combo_160

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `11.84%`
- CAGR: `1.85%`
- Sharpe: `0.861`
- Max drawdown: `-3.53%`
- Trades: `73`
- Fees total: `24.10`
- Funding total: `-154.72`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.10606098763122132`
- Median effective leverage: `0.05321394312622104`
- Min liquidation buffer: `941.6537507844482`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
