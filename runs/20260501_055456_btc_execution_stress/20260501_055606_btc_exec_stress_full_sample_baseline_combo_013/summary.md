# btc_exec_stress_full_sample_baseline_combo_013

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `131.77%`
- CAGR: `13.49%`
- Sharpe: `0.578`
- Max drawdown: `-35.77%`
- Trades: `189`
- Fees total: `46318.45`
- Funding total: `-39468.12`

## Liquidation Safety

- Max effective leverage: `0.9999988416656512`
- Median effective leverage: `0.9998791017732919`
- Min liquidation buffer: `98.80011583356905`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
