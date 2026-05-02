# btc_fixed_compare_window_004_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `22.09%`
- CAGR: `49.00%`
- Sharpe: `1.560`
- Max drawdown: `-13.61%`
- Trades: `19`
- Fees total: `1719.57`
- Funding total: `-3085.36`

## Liquidation Safety

- Max effective leverage: `0.9999883212523156`
- Median effective leverage: `0.999945606635589`
- Min liquidation buffer: `98.8011678884079`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
