# Mark Replay Comparison

- `full_sample` return delta (mark - last): `86.60%`.
  stop exits changed from `189` to `184`.

This comparison keeps alpha generation unchanged and only switches stop/liquidation trigger source from last to mark.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
