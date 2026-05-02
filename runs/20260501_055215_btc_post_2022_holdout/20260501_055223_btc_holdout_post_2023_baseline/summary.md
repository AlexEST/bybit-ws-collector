# btc_holdout_post_2023_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `41.49%`
- CAGR: `16.07%`
- Sharpe: `0.803`
- Max drawdown: `-24.68%`
- Trades: `55`
- Fees total: `5030.43`
- Funding total: `-1898.37`

## Liquidation Safety

- Max effective leverage: `0.9999989666359128`
- Median effective leverage: `0.9996033664140382`
- Min liquidation buffer: `98.8001033365155`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
