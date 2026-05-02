# btc_fixed_compare_window_008_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.82%`
- CAGR: `9.86%`
- Sharpe: `0.440`
- Max drawdown: `-16.49%`
- Trades: `14`
- Fees total: `1132.85`
- Funding total: `-2774.76`

## Liquidation Safety

- Max effective leverage: `0.9999164164113652`
- Median effective leverage: `0.9997553934050012`
- Min liquidation buffer: `98.8083590575435`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
