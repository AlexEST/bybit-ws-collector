# btc_fixed_compare_window_020_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `39.99%`
- CAGR: `95.83%`
- Sharpe: `2.349`
- Max drawdown: `-13.25%`
- Trades: `16`
- Fees total: `1454.81`
- Funding total: `-1360.53`

## Liquidation Safety

- Max effective leverage: `0.9999567397653322`
- Median effective leverage: `0.9997140589217364`
- Min liquidation buffer: `98.80432621061966`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
