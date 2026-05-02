# btc_fixed_compare_window_021_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `14.21%`
- CAGR: `30.79%`
- Sharpe: `1.135`
- Max drawdown: `-9.63%`
- Trades: `16`
- Fees total: `1361.56`
- Funding total: `-1452.96`

## Liquidation Safety

- Max effective leverage: `0.9999450122937874`
- Median effective leverage: `0.9995033082394739`
- Min liquidation buffer: `98.80549907300266`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
