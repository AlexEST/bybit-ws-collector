# Stop Execution Stress

- Mark stop replay total return at extra stop slippage 0 bps: `241.28%`.
- At extra stop slippage `10.0` bps: `183.77%`.
- Delta from baseline mark-stop replay: `-57.51%`.

Only stop exits receive extra slippage in this stress. Entries and non-stop exits keep the base execution slippage.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
