# btc_exec_stress_full_sample_defensive_combo_combo_010

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `44.97%`
- CAGR: `5.75%`
- Sharpe: `0.340`
- Max drawdown: `-40.48%`
- Trades: `178`
- Fees total: `21163.72`
- Funding total: `-21723.67`

## Liquidation Safety

- Max effective leverage: `0.9999948820812047`
- Median effective leverage: `0.9998582890537364`
- Min liquidation buffer: `98.80051179449885`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
