# btc_exec_stress_full_sample_defensive_combo_combo_020

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `21.35%`
- CAGR: `2.96%`
- Sharpe: `0.243`
- Max drawdown: `-43.74%`
- Trades: `178`
- Fees total: `38772.67`
- Funding total: `-20558.66`

## Liquidation Safety

- Max effective leverage: `0.9999937106622265`
- Median effective leverage: `0.9998290144271382`
- Min liquidation buffer: `98.80062893773295`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
