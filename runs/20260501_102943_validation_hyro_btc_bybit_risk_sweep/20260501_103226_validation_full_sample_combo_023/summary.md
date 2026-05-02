# validation_full_sample_combo_023

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.61%`
- CAGR: `0.90%`
- Sharpe: `1.032`
- Max drawdown: `-1.18%`
- Trades: `106`
- Fees total: `15.32`
- Funding total: `-48.35`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.06380835452301682`
- Median effective leverage: `0.022508406526255`
- Min liquidation buffer: `1565.992897349017`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
