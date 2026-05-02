# btc_fixed_compare_window_023_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-1.41%`
- CAGR: `-2.79%`
- Sharpe: `-0.012`
- Max drawdown: `-16.36%`
- Trades: `17`
- Fees total: `1282.20`
- Funding total: `-354.29`

## Liquidation Safety

- Max effective leverage: `0.999958642658873`
- Median effective leverage: `0.9994456009403687`
- Min liquidation buffer: `98.80413590516274`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
