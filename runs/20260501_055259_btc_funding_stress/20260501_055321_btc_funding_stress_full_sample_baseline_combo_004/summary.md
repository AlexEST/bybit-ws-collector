# btc_funding_stress_full_sample_baseline_combo_004

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `160.89%`
- CAGR: `15.53%`
- Sharpe: `0.640`
- Max drawdown: `-34.05%`
- Trades: `189`
- Fees total: `25628.44`
- Funding total: `-59754.68`

## Liquidation Safety

- Max effective leverage: `0.9999997548445027`
- Median effective leverage: `0.9999049150646808`
- Min liquidation buffer: `98.80002451555575`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
