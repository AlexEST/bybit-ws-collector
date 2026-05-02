# btc_funding_filter_falsification_oos_2025_random_p20_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `2.16%`
- CAGR: `2.17%`
- Sharpe: `0.236`
- Max drawdown: `-10.58%`
- Trades: `12`
- Fees total: `59.44`
- Funding total: `-8.17`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2025-01-01T00:00:00+00:00`
- Effective start: `2025-01-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9996057652790751`
- Median effective leverage: `0.9866024216289622`
- Min liquidation buffer: `98.83943902032367`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
