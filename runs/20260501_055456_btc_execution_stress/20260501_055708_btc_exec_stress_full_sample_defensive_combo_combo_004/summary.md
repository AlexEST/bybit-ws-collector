# btc_exec_stress_full_sample_defensive_combo_combo_004

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `113.30%`
- CAGR: `12.08%`
- Sharpe: `0.554`
- Max drawdown: `-37.49%`
- Trades: `178`
- Fees total: `20703.67`
- Funding total: `-24723.52`

## Liquidation Safety

- Max effective leverage: `0.9999982992523185`
- Median effective leverage: `0.9998694132479866`
- Min liquidation buffer: `98.8001700750574`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
