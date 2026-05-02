# Strict Mark Replay Comparison

- Strict period return delta (mark auto - last): `86.60%`.
  stop exits changed from `189` to `184`.
- strict_auto vs strict_explicit effective_start match: `True`.
- strict_auto vs strict_explicit fallback bars match: `True`.

Strict rerun should be used as the decision-grade reference when fallback bars are non-zero in full-sample mark replay.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
