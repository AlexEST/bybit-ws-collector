# btc_exec_stress_full_sample_defensive_combo_combo_012

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `149.88%`
- CAGR: `14.78%`
- Sharpe: `0.642`
- Max drawdown: `-36.24%`
- Trades: `178`
- Fees total: `42307.26`
- Funding total: `-26148.71`

## Liquidation Safety

- Max effective leverage: `0.9999985242723497`
- Median effective leverage: `0.9998856025225797`
- Min liquidation buffer: `98.80014757298281`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
