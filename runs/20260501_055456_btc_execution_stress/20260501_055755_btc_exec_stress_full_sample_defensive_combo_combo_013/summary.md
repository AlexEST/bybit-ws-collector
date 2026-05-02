# btc_exec_stress_full_sample_defensive_combo_combo_013

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `124.78%`
- CAGR: `12.97%`
- Sharpe: `0.583`
- Max drawdown: `-37.09%`
- Trades: `178`
- Fees total: `39937.49`
- Funding total: `-25190.00`

## Liquidation Safety

- Max effective leverage: `0.9999990142073785`
- Median effective leverage: `0.9999007099258623`
- Min liquidation buffer: `98.80009857935933`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
