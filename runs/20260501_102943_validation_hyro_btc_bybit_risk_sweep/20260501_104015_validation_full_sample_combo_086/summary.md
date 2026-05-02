# validation_full_sample_combo_086

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `7.59%`
- CAGR: `1.21%`
- Sharpe: `0.983`
- Max drawdown: `-1.39%`
- Trades: `130`
- Fees total: `30.87`
- Funding total: `-70.39`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.10193593794111265`
- Median effective leverage: `0.03721387634320399`
- Min liquidation buffer: `979.8082883405554`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
