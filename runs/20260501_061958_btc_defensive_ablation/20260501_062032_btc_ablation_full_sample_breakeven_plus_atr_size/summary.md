# btc_ablation_full_sample_breakeven_plus_atr_size

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `189.23%`
- CAGR: `17.34%`
- Sharpe: `0.699`
- Max drawdown: `-33.71%`
- Trades: `189`
- Fees total: `27523.68`
- Funding total: `-41336.21`

## Liquidation Safety

- Max effective leverage: `0.9999999539188368`
- Median effective leverage: `0.9998946940023435`
- Min liquidation buffer: `98.80000460811654`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
