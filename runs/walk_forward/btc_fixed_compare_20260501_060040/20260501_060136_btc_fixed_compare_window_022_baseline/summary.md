# btc_fixed_compare_window_022_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-8.68%`
- CAGR: `-16.68%`
- Sharpe: `-0.572`
- Max drawdown: `-24.68%`
- Trades: `17`
- Fees total: `1283.17`
- Funding total: `-397.13`

## Liquidation Safety

- Max effective leverage: `0.9998851137710363`
- Median effective leverage: `0.9994674789728145`
- Min liquidation buffer: `98.81148994293258`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
