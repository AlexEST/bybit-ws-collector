# validation_full_sample_combo_226

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `26.38%`
- CAGR: `3.91%`
- Sharpe: `0.963`
- Max drawdown: `-4.24%`
- Trades: `146`
- Fees total: `122.06`
- Funding total: `-239.66`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.3077735888459841`
- Median effective leverage: `0.12166106867312329`
- Min liquidation buffer: `323.71416945474795`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
