# validation_full_sample_combo_212

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `18.69%`
- CAGR: `2.85%`
- Sharpe: `0.812`
- Max drawdown: `-6.04%`
- Trades: `105`
- Fees total: `57.59`
- Funding total: `-255.80`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.20428703697638195`
- Median effective leverage: `0.08256739888391679`
- Min liquidation buffer: `488.30732009276346`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
