# btc_funding_stress_full_sample_defensive_combo_combo_004

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `159.36%`
- CAGR: `15.43%`
- Sharpe: `0.663`
- Max drawdown: `-35.40%`
- Trades: `178`
- Fees total: `22696.55`
- Funding total: `-39170.13`

## Liquidation Safety

- Max effective leverage: `0.9999981343094158`
- Median effective leverage: `0.9998596072256967`
- Min liquidation buffer: `98.8001865694065`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
