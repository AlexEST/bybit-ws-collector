# btc_funding_stress_full_sample_baseline_combo_003

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `196.12%`
- CAGR: `17.75%`
- Sharpe: `0.705`
- Max drawdown: `-33.86%`
- Trades: `189`
- Fees total: `28239.87`
- Funding total: `-42544.94`

## Liquidation Safety

- Max effective leverage: `0.9999974159182652`
- Median effective leverage: `0.9999085907131043`
- Min liquidation buffer: `98.80025840884123`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
