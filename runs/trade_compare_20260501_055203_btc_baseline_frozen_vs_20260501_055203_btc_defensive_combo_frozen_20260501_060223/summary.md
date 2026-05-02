# Trade Comparison

- Matched trades: `175`
- Unmatched baseline trades: `14`
- Unmatched defensive trades: `3`
- Total delta net PnL: `-19002.17`
- Mean delta net PnL: `-108.58`
- Median delta net PnL: `11.48`

Defensive improvement is concentrated in a narrower subset of trades rather than across the whole book.

Losers saved: `89` trades. Breakeven or better saves: `0`.
Big winners cut: `1` trades. Breakeven hurt on profitable trends: `0` trades.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
