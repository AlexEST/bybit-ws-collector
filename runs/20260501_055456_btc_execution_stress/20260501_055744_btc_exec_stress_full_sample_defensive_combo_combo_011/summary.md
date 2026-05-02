# btc_exec_stress_full_sample_defensive_combo_combo_011

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `168.21%`
- CAGR: `16.01%`
- Sharpe: `0.682`
- Max drawdown: `-35.67%`
- Trades: `178`
- Fees total: `43996.06`
- Funding total: `-26823.85`

## Liquidation Safety

- Max effective leverage: `0.999999063452917`
- Median effective leverage: `0.9999049494897903`
- Min liquidation buffer: `98.80009365479602`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
