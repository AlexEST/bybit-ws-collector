# Execution Stress


Higher slippage shifts entry and stop execution against the strategy without changing alpha signals, so this matrix is a direct execution-realism check rather than a re-optimization step.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
