# btc_stop_exec_stress_full_sample_last_stop_replay

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `154.68%`
- CAGR: `15.11%`
- Sharpe: `0.627`
- Max drawdown: `-35.04%`
- Trades: `189`
- Fees total: `32490.41`
- Funding total: `-40602.33`

## Liquidation Safety

- Max effective leverage: `0.999999123096878`
- Median effective leverage: `0.9999010787428213`
- Min liquidation buffer: `98.80008769038909`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
