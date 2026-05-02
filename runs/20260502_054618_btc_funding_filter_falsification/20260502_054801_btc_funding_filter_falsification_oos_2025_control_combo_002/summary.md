# btc_funding_filter_falsification_oos_2025_control_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `2.64%`
- CAGR: `2.65%`
- Sharpe: `0.272`
- Max drawdown: `-10.93%`
- Trades: `12`
- Fees total: `59.90`
- Funding total: `-8.10`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2025-01-01T00:00:00+00:00`
- Effective start: `2025-01-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9986843927314739`
- Median effective leverage: `0.9931226117281615`
- Min liquidation buffer: `98.93173403710934`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
