# btc_funding_filter_falsification_full_sample_random_p10_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `31.21%`
- CAGR: `4.57%`
- Sharpe: `0.299`
- Max drawdown: `-41.33%`
- Trades: `172`
- Fees total: `931.93`
- Funding total: `-1615.35`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999484788349594`
- Median effective leverage: `0.9964317251627801`
- Min liquidation buffer: `98.80515238196078`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
