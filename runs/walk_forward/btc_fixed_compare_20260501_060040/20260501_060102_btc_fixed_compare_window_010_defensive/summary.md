# btc_fixed_compare_window_010_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-6.37%`
- CAGR: `-12.38%`
- Sharpe: `-0.205`
- Max drawdown: `-22.07%`
- Trades: `17`
- Fees total: `1260.23`
- Funding total: `359.62`

## Liquidation Safety

- Max effective leverage: `0.9999639723158741`
- Median effective leverage: `0.9997115262030563`
- Min liquidation buffer: `98.80360289821667`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
