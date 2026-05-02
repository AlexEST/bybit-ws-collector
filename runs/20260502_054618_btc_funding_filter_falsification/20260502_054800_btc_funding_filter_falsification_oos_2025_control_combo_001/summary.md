# btc_funding_filter_falsification_oos_2025_control_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `3.79%`
- CAGR: `3.80%`
- Sharpe: `0.364`
- Max drawdown: `-10.62%`
- Trades: `12`
- Fees total: `60.12`
- Funding total: `-8.07`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2025-01-01T00:00:00+00:00`
- Effective start: `2025-01-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9991342235898718`
- Median effective leverage: `0.9893731032530366`
- Min liquidation buffer: `98.88665266284418`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
