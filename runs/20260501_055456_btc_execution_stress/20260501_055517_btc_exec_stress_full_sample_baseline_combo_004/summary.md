# btc_exec_stress_full_sample_baseline_combo_004

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `119.12%`
- CAGR: `12.54%`
- Sharpe: `0.549`
- Max drawdown: `-36.18%`
- Trades: `189`
- Fees total: `23969.67`
- Funding total: `-38791.21`

## Liquidation Safety

- Max effective leverage: `0.9999992415323167`
- Median effective leverage: `0.9998710120547081`
- Min liquidation buffer: `98.80007584682586`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
