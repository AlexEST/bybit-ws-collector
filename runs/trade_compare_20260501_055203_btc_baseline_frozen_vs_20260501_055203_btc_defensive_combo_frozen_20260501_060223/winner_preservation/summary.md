# Winner Preservation

- Top 10% winners count: `18`.
- Big winners worsened: `8` / `10`.
- Huge winners worsened: `10` / `13`.
- PnL lost on top 10% winners: `48045.41`.
- PnL saved on losers: `52976.36`.
- Winner preservation ratio: `0.8743083960034611`.

Lower winner-preservation ratio indicates convexity truncation risk in trend-following payout tails.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
