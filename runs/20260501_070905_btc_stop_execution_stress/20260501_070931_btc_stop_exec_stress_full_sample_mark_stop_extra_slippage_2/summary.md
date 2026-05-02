# btc_stop_exec_stress_full_sample_mark_stop_extra_slippage_2

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `228.92%`
- CAGR: `19.63%`
- Sharpe: `0.760`
- Max drawdown: `-32.06%`
- Trades: `184`
- Fees total: `38306.56`
- Funding total: `-46567.67`

## Liquidation Safety

- Max effective leverage: `0.9999999709450462`
- Median effective leverage: `0.9999175057427505`
- Min liquidation buffer: `98.80000290549546`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
