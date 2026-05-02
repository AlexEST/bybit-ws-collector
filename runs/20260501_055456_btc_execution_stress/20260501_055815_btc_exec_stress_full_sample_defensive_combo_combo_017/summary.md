# btc_exec_stress_full_sample_defensive_combo_combo_017

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `128.73%`
- CAGR: `13.26%`
- Sharpe: `0.593`
- Max drawdown: `-36.96%`
- Trades: `178`
- Fees total: `53759.47`
- Funding total: `-25351.31`

## Liquidation Safety

- Max effective leverage: `0.9999995860775436`
- Median effective leverage: `0.9998645863879158`
- Min liquidation buffer: `98.80004139226277`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
