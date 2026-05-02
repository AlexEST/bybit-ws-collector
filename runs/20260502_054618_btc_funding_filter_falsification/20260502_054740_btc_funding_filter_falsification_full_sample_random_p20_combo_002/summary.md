# btc_funding_filter_falsification_full_sample_random_p20_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `101.82%`
- CAGR: `12.24%`
- Sharpe: `0.548`
- Max drawdown: `-31.88%`
- Trades: `157`
- Fees total: `1176.25`
- Funding total: `-1873.24`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999621988167939`
- Median effective leverage: `0.9969353004380246`
- Min liquidation buffer: `98.80378026121895`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
