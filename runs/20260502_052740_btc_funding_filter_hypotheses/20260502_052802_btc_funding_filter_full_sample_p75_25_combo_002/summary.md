# btc_funding_filter_full_sample_p75_25_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `110.36%`
- CAGR: `13.01%`
- Sharpe: `0.600`
- Max drawdown: `-29.41%`
- Trades: `144`
- Fees total: `1124.83`
- Funding total: `-1458.20`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999919150158006`
- Median effective leverage: `0.9972356612718525`
- Min liquidation buffer: `98.80080850495668`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
