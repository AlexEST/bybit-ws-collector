# btc_exec_stress_full_sample_defensive_combo_combo_018

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `105.71%`
- CAGR: `11.47%`
- Sharpe: `0.534`
- Max drawdown: `-37.80%`
- Trades: `178`
- Fees total: `50781.39`
- Funding total: `-24434.95`

## Liquidation Safety

- Max effective leverage: `0.999999319732943`
- Median effective leverage: `0.999869678517074`
- Min liquidation buffer: `98.80006802675197`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
