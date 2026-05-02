# validation_full_sample_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `7.50%`
- CAGR: `1.19%`
- Sharpe: `0.849`
- Max drawdown: `-1.50%`
- Trades: `175`
- Fees total: `54.83`
- Funding total: `-52.42`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1348206969439197`
- Median effective leverage: `0.05003921735494145`
- Min liquidation buffer: `740.5258793847966`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
