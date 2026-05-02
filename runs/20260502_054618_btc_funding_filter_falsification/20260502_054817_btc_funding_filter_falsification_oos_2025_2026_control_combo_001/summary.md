# btc_funding_filter_falsification_oos_2025_2026_control_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `19.51%`
- CAGR: `14.36%`
- Sharpe: `0.965`
- Max drawdown: `-11.24%`
- Trades: `18`
- Fees total: `93.25`
- Funding total: `-6.86`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2025-01-01T00:00:00+00:00`
- Effective start: `2025-01-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9991342235898718`
- Median effective leverage: `0.9901541729189536`
- Min liquidation buffer: `98.88665266284418`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
