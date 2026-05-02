# btc_exec_stress_full_sample_baseline_combo_019

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `74.62%`
- CAGR: `8.75%`
- Sharpe: `0.432`
- Max drawdown: `-37.90%`
- Trades: `189`
- Fees total: `53242.87`
- Funding total: `-36338.31`

## Liquidation Safety

- Max effective leverage: `0.9999995880609522`
- Median effective leverage: `0.9998751337288577`
- Min liquidation buffer: `98.80004119392174`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
