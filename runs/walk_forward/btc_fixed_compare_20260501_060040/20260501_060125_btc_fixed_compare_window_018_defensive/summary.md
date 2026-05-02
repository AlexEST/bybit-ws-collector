# btc_fixed_compare_window_018_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `16.04%`
- CAGR: `34.60%`
- Sharpe: `1.207`
- Max drawdown: `-17.17%`
- Trades: `17`
- Fees total: `1537.40`
- Funding total: `-3676.84`

## Liquidation Safety

- Max effective leverage: `0.9999698971053655`
- Median effective leverage: `0.9997081932974864`
- Min liquidation buffer: `98.8030103800846`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
