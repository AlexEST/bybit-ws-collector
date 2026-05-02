# btc_stop_exec_stress_full_sample_mark_stop_extra_slippage_10

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `183.77%`
- CAGR: `17.00%`
- Sharpe: `0.682`
- Max drawdown: `-33.25%`
- Trades: `184`
- Fees total: `35266.57`
- Funding total: `-44440.00`

## Liquidation Safety

- Max effective leverage: `0.9999987274316318`
- Median effective leverage: `0.9999108375501194`
- Min liquidation buffer: `98.80012725699876`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
