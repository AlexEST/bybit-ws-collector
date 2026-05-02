# btc_funding_filter_falsification_full_sample_control_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `77.77%`
- CAGR: `9.92%`
- Sharpe: `0.469`
- Max drawdown: `-34.46%`
- Trades: `173`
- Fees total: `1168.10`
- Funding total: `-1829.33`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.99996288018527`
- Median effective leverage: `0.996724789628247`
- Min liquidation buffer: `98.80371211926618`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
