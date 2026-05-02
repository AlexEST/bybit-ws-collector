# Top Delta Trade Audit

- Total delta PnL across matched trades: `71961.47`
- Top positive bucket delta sum: `137621.78`
- Top negative bucket delta sum: `-48556.07`
- Top positive trades with fallback bars: `0`
- Top negative trades with fallback bars: `0`
Delta appears tail-driven: a smaller set of outsized trades dominates total improvement.
Tail concentration is common in trend-following systems, but strict coverage checks should confirm these tail trades are not artifacts of fallback bars.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
