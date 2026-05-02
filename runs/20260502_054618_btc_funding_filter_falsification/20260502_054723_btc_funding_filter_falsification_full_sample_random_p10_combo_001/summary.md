# btc_funding_filter_falsification_full_sample_random_p10_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `55.92%`
- CAGR: `7.58%`
- Sharpe: `0.398`
- Max drawdown: `-39.28%`
- Trades: `172`
- Fees total: `1016.09`
- Funding total: `-1681.82`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999269172020959`
- Median effective leverage: `0.996166987361163`
- Min liquidation buffer: `98.80730881393897`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
