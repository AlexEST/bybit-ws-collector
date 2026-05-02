# btc_fixed_compare_window_007_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `1.07%`
- CAGR: `2.15%`
- Sharpe: `0.232`
- Max drawdown: `-20.38%`
- Trades: `13`
- Fees total: `1043.95`
- Funding total: `-4809.28`

## Liquidation Safety

- Max effective leverage: `0.9999976584936008`
- Median effective leverage: `0.9996572230534276`
- Min liquidation buffer: `98.80023415118819`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
