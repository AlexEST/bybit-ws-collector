# btc_fixed_compare_window_006_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `25.68%`
- CAGR: `58.26%`
- Sharpe: `1.154`
- Max drawdown: `-20.80%`
- Trades: `18`
- Fees total: `1649.69`
- Funding total: `-15989.34`

## Liquidation Safety

- Max effective leverage: `0.9999932399999999`
- Median effective leverage: `0.9998112182870245`
- Min liquidation buffer: `98.8006760045698`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
