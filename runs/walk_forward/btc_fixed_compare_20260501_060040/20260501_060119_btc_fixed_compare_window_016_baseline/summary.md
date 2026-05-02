# btc_fixed_compare_window_016_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-0.50%`
- CAGR: `-0.99%`
- Sharpe: `0.030`
- Max drawdown: `-16.27%`
- Trades: `16`
- Fees total: `1319.90`
- Funding total: `-424.96`

## Liquidation Safety

- Max effective leverage: `0.9999988040264571`
- Median effective leverage: `0.9998585430143787`
- Min liquidation buffer: `98.80011959749731`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
