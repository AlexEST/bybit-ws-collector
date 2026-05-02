# btc_exec_stress_full_sample_baseline_combo_015

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `31.96%`
- CAGR: `4.26%`
- Sharpe: `0.289`
- Max drawdown: `-41.02%`
- Trades: `189`
- Fees total: `34668.33`
- Funding total: `-33570.58`

## Liquidation Safety

- Max effective leverage: `0.9999996447853193`
- Median effective leverage: `0.9998471378130482`
- Min liquidation buffer: `98.80003552148068`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
