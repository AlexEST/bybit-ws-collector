# validation_full_sample_combo_164

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `11.96%`
- CAGR: `1.87%`
- Sharpe: `0.820`
- Max drawdown: `-3.85%`
- Trades: `105`
- Fees total: `35.01`
- Funding total: `-155.90`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1371091232730732`
- Median effective leverage: `0.05047613175188028`
- Min liquidation buffer: `728.1460683928021`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
