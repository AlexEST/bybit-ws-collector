# btc_exec_stress_full_sample_baseline_combo_009

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `110.96%`
- CAGR: `11.89%`
- Sharpe: `0.529`
- Max drawdown: `-36.47%`
- Trades: `189`
- Fees total: `29367.88`
- Funding total: `-38362.14`

## Liquidation Safety

- Max effective leverage: `0.9999995585115448`
- Median effective leverage: `0.9998787696520992`
- Min liquidation buffer: `98.80004414886501`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
