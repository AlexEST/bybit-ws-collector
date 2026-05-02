# btc_exec_stress_full_sample_defensive_combo_combo_014

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `88.42%`
- CAGR: `10.01%`
- Sharpe: `0.485`
- Max drawdown: `-38.47%`
- Trades: `178`
- Fees total: `36353.15`
- Funding total: `-23708.93`

## Liquidation Safety

- Max effective leverage: `0.9999997316727189`
- Median effective leverage: `0.9998638931595887`
- Min liquidation buffer: `98.8000268327353`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
