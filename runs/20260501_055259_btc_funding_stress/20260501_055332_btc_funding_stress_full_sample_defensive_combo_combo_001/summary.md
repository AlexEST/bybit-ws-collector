# btc_funding_stress_full_sample_defensive_combo_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `236.16%`
- CAGR: `20.02%`
- Sharpe: `0.808`
- Max drawdown: `-34.86%`
- Trades: `178`
- Fees total: `27424.12`
- Funding total: `0.00`

## Liquidation Safety

- Max effective leverage: `0.9999997775558013`
- Median effective leverage: `0.9999068918568`
- Min liquidation buffer: `98.80002224442482`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
