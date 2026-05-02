# btc_exec_stress_full_sample_baseline_combo_011

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `179.78%`
- CAGR: `16.75%`
- Sharpe: `0.676`
- Max drawdown: `-34.32%`
- Trades: `189`
- Fees total: `51319.27`
- Funding total: `-41815.34`

## Liquidation Safety

- Max effective leverage: `0.9999981485211948`
- Median effective leverage: `0.9998947846687185`
- Min liquidation buffer: `98.8001851482233`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
