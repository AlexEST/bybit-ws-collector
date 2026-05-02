# btc_exec_stress_full_sample_defensive_combo_combo_016

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `145.47%`
- CAGR: `14.48%`
- Sharpe: `0.632`
- Max drawdown: `-36.39%`
- Trades: `178`
- Fees total: `55869.05`
- Funding total: `-25993.31`

## Liquidation Safety

- Max effective leverage: `0.9999995005798245`
- Median effective leverage: `0.9998770132096099`
- Min liquidation buffer: `98.80004994204249`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
