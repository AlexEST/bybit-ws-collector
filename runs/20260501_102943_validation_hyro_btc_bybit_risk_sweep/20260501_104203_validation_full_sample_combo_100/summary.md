# validation_full_sample_combo_100

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `7.79%`
- CAGR: `1.24%`
- Sharpe: `0.790`
- Max drawdown: `-2.53%`
- Trades: `105`
- Fees total: `23.16`
- Funding total: `-105.55`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.09394723567712096`
- Median effective leverage: `0.034807636087600895`
- Min liquidation buffer: `1063.2272743019416`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
