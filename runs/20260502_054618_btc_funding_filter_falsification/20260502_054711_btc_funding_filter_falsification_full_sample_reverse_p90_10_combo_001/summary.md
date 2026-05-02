# btc_funding_filter_falsification_full_sample_reverse_p90_10_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `94.09%`
- CAGR: `11.52%`
- Sharpe: `0.526`
- Max drawdown: `-38.19%`
- Trades: `161`
- Fees total: `1135.13`
- Funding total: `-1804.46`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999825268965021`
- Median effective leverage: `0.9969746006442918`
- Min liquidation buffer: `98.80174734088125`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
