# btc_funding_stress_full_sample_defensive_combo_combo_003

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `182.83%`
- CAGR: `16.94%`
- Sharpe: `0.712`
- Max drawdown: `-35.22%`
- Trades: `178`
- Fees total: `24164.12`
- Funding total: `-27332.54`

## Liquidation Safety

- Max effective leverage: `0.9999997115063051`
- Median effective leverage: `0.9998906952171867`
- Min liquidation buffer: `98.80002884937781`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
