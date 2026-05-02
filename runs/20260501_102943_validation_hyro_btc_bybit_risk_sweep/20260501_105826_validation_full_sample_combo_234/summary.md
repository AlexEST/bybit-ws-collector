# validation_full_sample_combo_234

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `19.66%`
- CAGR: `2.99%`
- Sharpe: `0.809`
- Max drawdown: `-4.57%`
- Trades: `116`
- Fees total: `94.71`
- Funding total: `-220.28`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.26186057563797577`
- Median effective leverage: `0.12402626963294314`
- Min liquidation buffer: `380.68260969169626`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
