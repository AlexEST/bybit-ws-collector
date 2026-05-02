# btc_funding_filter_full_sample_p75_25_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `142.69%`
- CAGR: `15.69%`
- Sharpe: `0.692`
- Max drawdown: `-29.03%`
- Trades: `144`
- Fees total: `1216.64`
- Funding total: `-1516.53`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999849151043173`
- Median effective leverage: `0.9974556610654881`
- Min liquidation buffer: `98.80150851232402`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
