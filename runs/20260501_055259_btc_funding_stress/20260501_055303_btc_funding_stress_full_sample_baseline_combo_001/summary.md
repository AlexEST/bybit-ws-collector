# btc_funding_stress_full_sample_baseline_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `280.63%`
- CAGR: `22.29%`
- Sharpe: `0.836`
- Max drawdown: `-33.48%`
- Trades: `189`
- Fees total: `34340.23`
- Funding total: `0.00`

## Liquidation Safety

- Max effective leverage: `0.9999997775558013`
- Median effective leverage: `0.9999231504579686`
- Min liquidation buffer: `98.80002224442482`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
