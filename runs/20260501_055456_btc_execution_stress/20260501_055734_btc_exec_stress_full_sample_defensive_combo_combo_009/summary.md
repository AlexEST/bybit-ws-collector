# btc_exec_stress_full_sample_defensive_combo_combo_009

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `105.86%`
- CAGR: `11.48%`
- Sharpe: `0.534`
- Max drawdown: `-37.77%`
- Trades: `178`
- Fees total: `25394.39`
- Funding total: `-24426.24`

## Liquidation Safety

- Max effective leverage: `0.9999997380939001`
- Median effective leverage: `0.9998672619553932`
- Min liquidation buffer: `98.80002619061685`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
