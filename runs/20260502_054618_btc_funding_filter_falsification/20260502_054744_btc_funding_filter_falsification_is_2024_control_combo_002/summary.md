# btc_funding_filter_falsification_is_2024_control_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `13.36%`
- CAGR: `13.37%`
- Sharpe: `0.707`
- Max drawdown: `-18.42%`
- Trades: `18`
- Fees total: `90.04`
- Funding total: `-86.28`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2024-01-01T00:00:00+00:00`
- Effective start: `2024-01-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9997347656433797`
- Median effective leverage: `0.9925810929481312`
- Min liquidation buffer: `98.82653047245482`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
