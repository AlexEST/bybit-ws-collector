# validation_full_sample_combo_161

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `17.11%`
- CAGR: `2.62%`
- Sharpe: `0.851`
- Max drawdown: `-3.38%`
- Trades: `195`
- Fees total: `131.37`
- Funding total: `-114.50`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.2714639107473263`
- Median effective leverage: `0.10494193409625913`
- Min liquidation buffer: `367.1730913796427`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
