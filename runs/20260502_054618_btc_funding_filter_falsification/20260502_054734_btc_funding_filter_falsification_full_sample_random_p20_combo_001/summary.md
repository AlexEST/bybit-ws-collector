# btc_funding_filter_falsification_full_sample_random_p20_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `135.63%`
- CAGR: `15.13%`
- Sharpe: `0.638`
- Max drawdown: `-30.51%`
- Trades: `157`
- Fees total: `1280.22`
- Funding total: `-1951.89`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999991492702361`
- Median effective leverage: `0.9971308698849352`
- Min liquidation buffer: `98.80008507304876`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
