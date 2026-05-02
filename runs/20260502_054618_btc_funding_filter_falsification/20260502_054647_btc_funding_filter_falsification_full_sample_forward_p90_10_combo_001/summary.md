# btc_funding_filter_falsification_full_sample_forward_p90_10_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `113.07%`
- CAGR: `13.25%`
- Sharpe: `0.580`
- Max drawdown: `-30.83%`
- Trades: `165`
- Fees total: `1201.09`
- Funding total: `-1832.92`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999956523103244`
- Median effective leverage: `0.9971377691691401`
- Min liquidation buffer: `98.8004347708578`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
