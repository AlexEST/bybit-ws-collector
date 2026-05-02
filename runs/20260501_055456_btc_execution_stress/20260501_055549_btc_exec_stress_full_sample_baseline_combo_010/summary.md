# btc_exec_stress_full_sample_baseline_combo_010

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `45.02%`
- CAGR: `5.76%`
- Sharpe: `0.337`
- Max drawdown: `-39.25%`
- Trades: `189`
- Fees total: `24213.58`
- Funding total: `-34440.14`

## Liquidation Safety

- Max effective leverage: `0.9999975391562353`
- Median effective leverage: `0.9998498935794077`
- Min liquidation buffer: `98.80024608498204`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
