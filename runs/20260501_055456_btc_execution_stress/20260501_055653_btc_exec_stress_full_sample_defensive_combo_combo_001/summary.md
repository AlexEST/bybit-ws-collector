# btc_exec_stress_full_sample_defensive_combo_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `203.58%`
- CAGR: `18.20%`
- Sharpe: `0.751`
- Max drawdown: `-34.64%`
- Trades: `178`
- Fees total: `25146.52`
- Funding total: `-28054.75`

## Liquidation Safety

- Max effective leverage: `0.9999987342131107`
- Median effective leverage: `0.999875699261674`
- Min liquidation buffer: `98.80012657884915`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
