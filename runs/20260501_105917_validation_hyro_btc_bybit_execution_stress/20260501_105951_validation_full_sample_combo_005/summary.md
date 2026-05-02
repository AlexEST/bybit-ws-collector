# validation_full_sample_combo_005

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.50%`
- CAGR: `1.04%`
- Sharpe: `0.737`
- Max drawdown: `-1.61%`
- Trades: `175`
- Fees total: `54.66`
- Funding total: `-52.24`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.13519513123794458`
- Median effective leverage: `0.05022549571129449`
- Min liquidation buffer: `738.4716071379756`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
