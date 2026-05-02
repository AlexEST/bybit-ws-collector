# btc_fixed_compare_window_018_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `10.08%`
- CAGR: `21.16%`
- Sharpe: `0.817`
- Max drawdown: `-21.42%`
- Trades: `18`
- Fees total: `1605.74`
- Funding total: `-3769.26`

## Liquidation Safety

- Max effective leverage: `0.9999934524566971`
- Median effective leverage: `0.9997085746536827`
- Min liquidation buffer: `98.80065475861734`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
