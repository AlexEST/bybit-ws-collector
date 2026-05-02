# validation_full_sample_combo_045

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.49%`
- CAGR: `0.72%`
- Sharpe: `0.724`
- Max drawdown: `-1.13%`
- Trades: `140`
- Fees total: `32.71`
- Funding total: `-36.21`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.09044373845333328`
- Median effective leverage: `0.039511292084185065`
- Min liquidation buffer: `1104.4597362082452`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
