# btc_funding_filter_falsification_full_sample_forward_p85_15_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `197.70%`
- CAGR: `19.65%`
- Sharpe: `0.793`
- Max drawdown: `-30.85%`
- Trades: `154`
- Fees total: `1487.25`
- Funding total: `-2060.56`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.999965595928393`
- Median effective leverage: `0.9978065544635347`
- Min liquidation buffer: `98.80344052552879`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
