# btc_funding_stress_full_sample_baseline_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `235.83%`
- CAGR: `20.01%`
- Sharpe: `0.771`
- Max drawdown: `-33.67%`
- Trades: `189`
- Fees total: `31132.31`
- Funding total: `-22740.34`

## Liquidation Safety

- Max effective leverage: `0.9999992257485801`
- Median effective leverage: `0.9999152873199386`
- Min liquidation buffer: `98.80007742520193`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
