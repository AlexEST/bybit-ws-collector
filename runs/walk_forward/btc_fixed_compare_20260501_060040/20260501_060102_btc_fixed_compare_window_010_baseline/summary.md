# btc_fixed_compare_window_010_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-5.38%`
- CAGR: `-10.52%`
- Sharpe: `-0.129`
- Max drawdown: `-23.55%`
- Trades: `17`
- Fees total: `1277.91`
- Funding total: `446.90`

## Liquidation Safety

- Max effective leverage: `0.9999765110117322`
- Median effective leverage: `0.999817635070898`
- Min liquidation buffer: `98.80234895400133`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
