# btc_funding_filter_falsification_full_sample_forward_p85_15_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `155.47%`
- CAGR: `16.68%`
- Sharpe: `0.700`
- Max drawdown: `-32.10%`
- Trades: `154`
- Fees total: `1367.05`
- Funding total: `-1971.33`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999763059189217`
- Median effective leverage: `0.9979116109710149`
- Min liquidation buffer: `98.8023694642501`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
