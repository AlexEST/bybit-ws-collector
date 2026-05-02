# btc_exec_stress_full_sample_baseline_combo_012

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `159.43%`
- CAGR: `15.43%`
- Sharpe: `0.636`
- Max drawdown: `-34.91%`
- Trades: `189`
- Fees total: `49236.20`
- Funding total: `-40847.37`

## Liquidation Safety

- Max effective leverage: `0.9999985242723497`
- Median effective leverage: `0.9998893708175514`
- Min liquidation buffer: `98.80014757298281`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
