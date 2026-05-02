# Strategy Reconciliation

- Total equity delta (defensive - baseline): `-13298.65`
- Matched trade delta: `-19002.17`
- Unmatched baseline contribution: `1262.05`
- Unmatched defensive contribution: `4441.46`
- Position sizing delta estimate: `-13881.19`
- Fees delta: `-4075.75`
- Funding delta: `15212.41`
- Exposure delta: `-0.0133`
- Compounding delta estimate: `-4898.21`
- Residual unexplained delta: `18779.40`

Holdout can still look better for defensive even with negative matched-trade delta when unmatched defensive trades and path-dependent compounding contribute enough positive PnL.
Unmatched trades explain whether the overlay changes trade participation beyond one-to-one matched entries.
Position sizing and exposure deltas indicate how risk overlays changed capital deployment, which can dominate small matched-trade differences.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
