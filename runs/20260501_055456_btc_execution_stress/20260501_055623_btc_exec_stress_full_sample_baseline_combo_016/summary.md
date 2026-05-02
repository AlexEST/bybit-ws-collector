# btc_exec_stress_full_sample_baseline_combo_016

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `154.57%`
- CAGR: `15.10%`
- Sharpe: `0.626`
- Max drawdown: `-35.06%`
- Trades: `189`
- Fees total: `64981.79`
- Funding total: `-40624.40`

## Liquidation Safety

- Max effective leverage: `0.9999982701010447`
- Median effective leverage: `0.9998725119590554`
- Min liquidation buffer: `98.80017299019478`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
