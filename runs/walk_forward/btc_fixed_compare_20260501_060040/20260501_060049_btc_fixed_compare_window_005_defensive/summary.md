# btc_fixed_compare_window_005_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `23.55%`
- CAGR: `53.29%`
- Sharpe: `1.327`
- Max drawdown: `-18.14%`
- Trades: `18`
- Fees total: `1591.79`
- Funding total: `-4232.80`

## Liquidation Safety

- Max effective leverage: `0.9999860403764977`
- Median effective leverage: `0.99990937157607`
- Min liquidation buffer: `98.8013959818376`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
