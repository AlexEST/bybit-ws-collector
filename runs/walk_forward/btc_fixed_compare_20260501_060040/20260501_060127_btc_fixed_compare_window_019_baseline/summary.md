# btc_fixed_compare_window_019_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `0.33%`
- CAGR: `0.66%`
- Sharpe: `0.164`
- Max drawdown: `-21.42%`
- Trades: `16`
- Fees total: `1210.14`
- Funding total: `-1836.55`

## Liquidation Safety

- Max effective leverage: `0.9999910005922362`
- Median effective leverage: `0.9996028263324739`
- Min liquidation buffer: `98.80089994887538`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
