# btc_exec_stress_full_sample_baseline_combo_005

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `50.62%`
- CAGR: `6.36%`
- Sharpe: `0.356`
- Max drawdown: `-38.97%`
- Trades: `189`
- Fees total: `19739.22`
- Funding total: `-34797.20`

## Liquidation Safety

- Max effective leverage: `0.999998617735675`
- Median effective leverage: `0.9998837651231453`
- Min liquidation buffer: `98.80013822662356`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
