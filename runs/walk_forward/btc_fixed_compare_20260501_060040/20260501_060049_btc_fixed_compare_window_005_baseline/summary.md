# btc_fixed_compare_window_005_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `38.68%`
- CAGR: `93.58%`
- Sharpe: `1.549`
- Max drawdown: `-20.80%`
- Trades: `22`
- Fees total: `2032.40`
- Funding total: `-14121.74`

## Liquidation Safety

- Max effective leverage: `0.9999860403764977`
- Median effective leverage: `0.99990937157607`
- Min liquidation buffer: `98.8013959818376`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
