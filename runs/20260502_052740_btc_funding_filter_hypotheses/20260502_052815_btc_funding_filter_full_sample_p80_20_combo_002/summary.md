# btc_funding_filter_full_sample_p80_20_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `131.51%`
- CAGR: `14.80%`
- Sharpe: `0.650`
- Max drawdown: `-29.06%`
- Trades: `150`
- Fees total: `1256.18`
- Funding total: `-1711.82`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999950443759946`
- Median effective leverage: `0.9973256595215513`
- Min liquidation buffer: `98.80049556485636`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
