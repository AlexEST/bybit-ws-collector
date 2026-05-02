# btc_stop_exec_stress_full_sample_mark_stop_extra_slippage_0

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `241.28%`
- CAGR: `20.30%`
- Sharpe: `0.779`
- Max drawdown: `-31.76%`
- Trades: `184`
- Fees total: `39115.08`
- Funding total: `-47120.14`

## Liquidation Safety

- Max effective leverage: `0.9999998008807282`
- Median effective leverage: `0.9999151839540056`
- Min liquidation buffer: `98.80001991193114`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
