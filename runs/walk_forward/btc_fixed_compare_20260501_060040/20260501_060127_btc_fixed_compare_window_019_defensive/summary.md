# btc_fixed_compare_window_019_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.75%`
- CAGR: `11.75%`
- Sharpe: `0.538`
- Max drawdown: `-17.17%`
- Trades: `15`
- Fees total: `1188.75`
- Funding total: `-1769.27`

## Liquidation Safety

- Max effective leverage: `0.9999303264929157`
- Median effective leverage: `0.9996175159507334`
- Min liquidation buffer: `98.80696783618201`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
