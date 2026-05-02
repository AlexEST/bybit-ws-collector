# btc_funding_filter_falsification_full_sample_reverse_p85_15_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `60.42%`
- CAGR: `8.08%`
- Sharpe: `0.417`
- Max drawdown: `-41.19%`
- Trades: `155`
- Fees total: `936.26`
- Funding total: `-1526.99`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999994747148855`
- Median effective leverage: `0.9964284268343588`
- Min liquidation buffer: `98.80005252853904`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
