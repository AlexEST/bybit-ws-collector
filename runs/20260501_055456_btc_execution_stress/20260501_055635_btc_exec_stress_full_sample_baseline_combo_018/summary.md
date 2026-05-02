# btc_exec_stress_full_sample_baseline_combo_018

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `110.83%`
- CAGR: `11.88%`
- Sharpe: `0.529`
- Max drawdown: `-36.50%`
- Trades: `189`
- Fees total: `58730.44`
- Funding total: `-38381.34`

## Liquidation Safety

- Max effective leverage: `0.999999319732943`
- Median effective leverage: `0.9998643445430453`
- Min liquidation buffer: `98.80006802675197`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
