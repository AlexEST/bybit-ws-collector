# validation_full_sample_combo_118

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `9.94%`
- CAGR: `1.57%`
- Sharpe: `0.905`
- Max drawdown: `-2.00%`
- Trades: `130`
- Fees total: `44.85`
- Funding total: `-100.90`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1418285175043177`
- Median effective leverage: `0.054566325755607256`
- Min liquidation buffer: `703.876819243744`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
