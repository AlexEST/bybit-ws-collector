# Defensive Component Ablation

- Main improvement driver by Sharpe delta: `funding_cap_only` (Sharpe delta `0.022`).
- Strongest winner-truncation proxy (avg trade deterioration): `cooldown_only` (avg trade delta `-70.84`).
- Highest cost-sensitivity proxy (fees per trade): `breakeven_only`.
Prefer a smaller overlay subset; full combo does not dominate baseline consistently.

Execution-stress impact is approximated here via trade frequency and fee burden. Confirm final decision against dedicated execution stress matrices.

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
