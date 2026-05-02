# btc_funding_filter_falsification_full_sample_reverse_p85_15_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `87.33%`
- CAGR: `10.87%`
- Sharpe: `0.509`
- Max drawdown: `-38.35%`
- Trades: `155`
- Fees total: `1014.33`
- Funding total: `-1585.37`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.999950324040717`
- Median effective leverage: `0.9969445733706276`
- Min liquidation buffer: `98.80496784271064`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
