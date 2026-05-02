# validation_full_sample_combo_233

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `20.82%`
- CAGR: `3.15%`
- Sharpe: `0.752`
- Max drawdown: `-4.28%`
- Trades: `155`
- Fees total: `163.13`
- Funding total: `-163.27`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.35098229176059587`
- Median effective leverage: `0.16152664383363718`
- Min liquidation buffer: `283.71465907975136`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
