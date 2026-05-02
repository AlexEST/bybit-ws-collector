# btc_exec_stress_full_sample_defensive_combo_combo_019

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `72.41%`
- CAGR: `8.55%`
- Sharpe: `0.436`
- Max drawdown: `-39.17%`
- Trades: `178`
- Fees total: `46285.49`
- Funding total: `-23024.21`

## Liquidation Safety

- Max effective leverage: `0.999999545423652`
- Median effective leverage: `0.9998588348129009`
- Min liquidation buffer: `98.80004545765546`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
