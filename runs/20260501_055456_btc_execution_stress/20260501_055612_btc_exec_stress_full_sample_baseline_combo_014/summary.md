# btc_exec_stress_full_sample_baseline_combo_014

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `91.98%`
- CAGR: `10.32%`
- Sharpe: `0.481`
- Max drawdown: `-37.19%`
- Trades: `189`
- Fees total: `41928.60`
- Funding total: `-37329.25`

## Liquidation Safety

- Max effective leverage: `0.999999324972398`
- Median effective leverage: `0.999877780137509`
- Min liquidation buffer: `98.80006750280577`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
