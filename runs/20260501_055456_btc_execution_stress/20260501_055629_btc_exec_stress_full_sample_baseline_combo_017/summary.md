# btc_exec_stress_full_sample_baseline_combo_017

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `136.04%`
- CAGR: `13.80%`
- Sharpe: `0.587`
- Max drawdown: `-35.64%`
- Trades: `189`
- Fees total: `62377.80`
- Funding total: `-39699.88`

## Liquidation Safety

- Max effective leverage: `0.9999995860775436`
- Median effective leverage: `0.9998952271303948`
- Min liquidation buffer: `98.80004139226277`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
