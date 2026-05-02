# btc_exec_stress_full_sample_baseline_combo_003

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `164.51%`
- CAGR: `15.77%`
- Sharpe: `0.646`
- Max drawdown: `-34.74%`
- Trades: `189`
- Fees total: `26532.99`
- Funding total: `-41071.31`

## Liquidation Safety

- Max effective leverage: `0.9999997438004166`
- Median effective leverage: `0.9999102670773169`
- Min liquidation buffer: `98.8000256199649`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
