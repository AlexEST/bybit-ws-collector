# btc_funding_filter_falsification_full_sample_control_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `110.99%`
- CAGR: `13.06%`
- Sharpe: `0.566`
- Max drawdown: `-33.18%`
- Trades: `173`
- Fees total: `1278.56`
- Funding total: `-1914.16`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999867853417487`
- Median effective leverage: `0.996895199225691`
- Min liquidation buffer: `98.80132148328808`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
