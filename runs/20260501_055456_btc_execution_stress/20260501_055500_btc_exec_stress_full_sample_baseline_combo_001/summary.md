# btc_exec_stress_full_sample_baseline_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `219.25%`
- CAGR: `19.10%`
- Sharpe: `0.745`
- Max drawdown: `-33.27%`
- Trades: `189`
- Fees total: `29453.83`
- Funding total: `-43575.22`

## Liquidation Safety

- Max effective leverage: `0.9999999924320038`
- Median effective leverage: `0.9999112442886029`
- Min liquidation buffer: `98.80000075679962`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
