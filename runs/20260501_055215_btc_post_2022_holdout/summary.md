# Post-2022 Holdout

- `post_2022`: defensive `helps` with return delta `17.24%`.
- `post_2023`: defensive `helps` with return delta `5.93%`.
- `post_2024`: defensive `helps` with return delta `2.35%`.

Defensive combo was created after diagnosing 2022, so better 2022 behavior is not independent evidence of edge. The relevant test is whether the advantage survives on 2023+ holdouts.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
