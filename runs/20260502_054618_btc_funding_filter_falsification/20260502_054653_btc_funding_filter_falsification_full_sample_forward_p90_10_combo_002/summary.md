# btc_funding_filter_falsification_full_sample_forward_p90_10_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `80.86%`
- CAGR: `10.23%`
- Sharpe: `0.484`
- Max drawdown: `-32.09%`
- Trades: `165`
- Fees total: `1100.84`
- Funding total: `-1757.48`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999838210220728`
- Median effective leverage: `0.9968422690076495`
- Min liquidation buffer: `98.80161792396908`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
