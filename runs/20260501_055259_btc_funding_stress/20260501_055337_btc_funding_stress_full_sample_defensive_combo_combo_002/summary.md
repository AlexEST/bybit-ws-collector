# btc_funding_stress_full_sample_defensive_combo_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `208.35%`
- CAGR: `18.47%`
- Sharpe: `0.760`
- Max drawdown: `-35.04%`
- Trades: `178`
- Fees total: `25737.06`
- Funding total: `-14311.74`

## Liquidation Safety

- Max effective leverage: `0.9999992257485801`
- Median effective leverage: `0.9999070570913688`
- Min liquidation buffer: `98.80007742520193`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
