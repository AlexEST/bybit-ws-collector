# validation_full_sample_combo_187

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `13.25%`
- CAGR: `2.06%`
- Sharpe: `0.910`
- Max drawdown: `-3.11%`
- Trades: `94`
- Fees total: `39.15`
- Funding total: `-135.48`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.13731963519301082`
- Median effective leverage: `0.06930193631745377`
- Min liquidation buffer: `727.0279759878775`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
