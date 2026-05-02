# validation_full_sample_combo_066

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `8.41%`
- CAGR: `1.33%`
- Sharpe: `1.041`
- Max drawdown: `-1.34%`
- Trades: `146`
- Fees total: `34.25`
- Funding total: `-69.73`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.10261868121622773`
- Median effective leverage: `0.03670568482728294`
- Min liquidation buffer: `973.2814376369745`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
