# btc_exec_stress_full_sample_defensive_combo_combo_007

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `173.00%`
- CAGR: `16.32%`
- Sharpe: `0.692`
- Max drawdown: `-35.51%`
- Trades: `178`
- Fees total: `29616.45`
- Funding total: `-26985.78`

## Liquidation Safety

- Max effective leverage: `0.9999996118538758`
- Median effective leverage: `0.9998858124258188`
- Min liquidation buffer: `98.80003881462748`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
