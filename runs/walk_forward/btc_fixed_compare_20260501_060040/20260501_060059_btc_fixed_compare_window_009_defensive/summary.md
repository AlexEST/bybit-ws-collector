# btc_fixed_compare_window_009_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `3.51%`
- CAGR: `7.22%`
- Sharpe: `0.372`
- Max drawdown: `-29.11%`
- Trades: `17`
- Fees total: `1356.44`
- Funding total: `-1870.56`

## Liquidation Safety

- Max effective leverage: `0.9999898733483525`
- Median effective leverage: `0.9997239593588066`
- Min liquidation buffer: `98.80101267541976`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
