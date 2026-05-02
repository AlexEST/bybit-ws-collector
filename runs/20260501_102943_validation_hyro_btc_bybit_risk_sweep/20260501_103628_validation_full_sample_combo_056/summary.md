# validation_full_sample_combo_056

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `6.27%`
- CAGR: `1.00%`
- Sharpe: `0.935`
- Max drawdown: `-1.53%`
- Trades: `92`
- Fees total: `13.71`
- Funding total: `-68.70`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.06650181287672487`
- Median effective leverage: `0.022732103698317435`
- Min liquidation buffer: `1502.5184051714664`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
