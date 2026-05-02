# btc_fixed_compare_window_003_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `19.99%`
- CAGR: `43.62%`
- Sharpe: `1.582`
- Max drawdown: `-7.68%`
- Trades: `10`
- Fees total: `899.76`
- Funding total: `-1998.46`

## Liquidation Safety

- Max effective leverage: `0.9999956694419019`
- Median effective leverage: `0.9999610881595781`
- Min liquidation buffer: `98.8004330576852`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
