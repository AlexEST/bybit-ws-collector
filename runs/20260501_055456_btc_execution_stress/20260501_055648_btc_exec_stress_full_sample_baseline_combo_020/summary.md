# btc_exec_stress_full_sample_baseline_combo_020

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `20.03%`
- CAGR: `2.79%`
- Sharpe: `0.241`
- Max drawdown: `-42.77%`
- Trades: `189`
- Fees total: `44151.67`
- Funding total: `-32739.67`

## Liquidation Safety

- Max effective leverage: `0.9999999523503208`
- Median effective leverage: `0.9998587823341135`
- Min liquidation buffer: `98.80000476496815`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
