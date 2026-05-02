# btc_exec_stress_full_sample_defensive_combo_combo_015

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `32.63%`
- CAGR: `4.34%`
- Sharpe: `0.292`
- Max drawdown: `-41.95%`
- Trades: `178`
- Fees total: `30371.75`
- Funding total: `-21126.96`

## Liquidation Safety

- Max effective leverage: `0.9999996447853193`
- Median effective leverage: `0.9998296353217746`
- Min liquidation buffer: `98.80003552148068`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
