# btc_fixed_compare_window_020_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `36.84%`
- CAGR: `87.13%`
- Sharpe: `2.184`
- Max drawdown: `-15.20%`
- Trades: `17`
- Fees total: `1528.25`
- Funding total: `-1333.68`

## Liquidation Safety

- Max effective leverage: `0.9998981459999999`
- Median effective leverage: `0.9997151709206806`
- Min liquidation buffer: `98.81018643752941`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
