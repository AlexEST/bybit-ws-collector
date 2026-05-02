# Mark Coverage Audit

- Total last bars: `14558`
- Total mark bars: `13926`
- Matched bars: `13924`
- Missing mark bars: `634`
- Fallback bars: `634`
- First mark bar: `2019-12-23T08:00:00+00:00`
- Last mark bar: `2026-05-01T04:00:00+00:00`
- First full coverage time: `2019-12-23T08:00:00+00:00`
- Recommended strict start date: `2019-12-23`
- Longest missing streak: `634` bars
- Missing streak count: `1`

Fallback bars appear to be outside active trade bars.
Full-sample mark replay should be treated as provisional until strict zero-fallback rerun is confirmed.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
