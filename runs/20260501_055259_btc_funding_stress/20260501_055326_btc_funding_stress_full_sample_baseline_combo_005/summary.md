# btc_funding_stress_full_sample_baseline_combo_005

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `129.76%`
- CAGR: `13.34%`
- Sharpe: `0.574`
- Max drawdown: `-34.24%`
- Trades: `189`
- Fees total: `23276.02`
- Funding total: `-74682.39`

## Liquidation Safety

- Max effective leverage: `0.9999987518528725`
- Median effective leverage: `0.9998816459296117`
- Min liquidation buffer: `98.80012481486854`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
