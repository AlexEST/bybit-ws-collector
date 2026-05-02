# btc_stop_exec_stress_full_sample_mark_stop_extra_slippage_5

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `211.22%`
- CAGR: `18.64%`
- Sharpe: `0.731`
- Max drawdown: `-32.51%`
- Trades: `184`
- Fees total: `37129.88`
- Funding total: `-45750.15`

## Liquidation Safety

- Max effective leverage: `0.9999997708914026`
- Median effective leverage: `0.999901548572423`
- Min liquidation buffer: `98.80002291086498`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
