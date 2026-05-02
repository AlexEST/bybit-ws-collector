# btc_exec_stress_full_sample_defensive_combo_combo_005

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `50.21%`
- CAGR: `6.32%`
- Sharpe: `0.360`
- Max drawdown: `-40.21%`
- Trades: `178`
- Fees total: `17236.10`
- Funding total: `-21969.92`

## Liquidation Safety

- Max effective leverage: `0.9999982602374596`
- Median effective leverage: `0.9998170555006557`
- Min liquidation buffer: `98.8001739765567`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
