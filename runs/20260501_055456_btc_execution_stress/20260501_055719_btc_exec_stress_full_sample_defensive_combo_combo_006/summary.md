# btc_exec_stress_full_sample_defensive_combo_combo_006

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `193.00%`
- CAGR: `17.57%`
- Sharpe: `0.731`
- Max drawdown: `-34.94%`
- Trades: `178`
- Fees total: `30812.25`
- Funding total: `-27694.50`

## Liquidation Safety

- Max effective leverage: `0.9999984797293991`
- Median effective leverage: `0.9998981704486701`
- Min liquidation buffer: `98.8001520272912`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
