# btc_exec_stress_full_sample_baseline_combo_006

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `207.46%`
- CAGR: `18.42%`
- Sharpe: `0.725`
- Max drawdown: `-33.57%`
- Trades: `189`
- Fees total: `36051.90`
- Funding total: `-43063.15`

## Liquidation Safety

- Max effective leverage: `0.9999997260472364`
- Median effective leverage: `0.9999080851346335`
- Min liquidation buffer: `98.80002739528386`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
