# validation_full_sample_combo_203

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `19.76%`
- CAGR: `3.00%`
- Sharpe: `0.878`
- Max drawdown: `-4.90%`
- Trades: `94`
- Fees total: `62.69`
- Funding total: `-217.00`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.2108974917180037`
- Median effective leverage: `0.10152808499736772`
- Min liquidation buffer: `472.96400823634497`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
