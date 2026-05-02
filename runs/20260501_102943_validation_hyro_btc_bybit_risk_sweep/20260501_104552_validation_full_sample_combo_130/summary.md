# validation_full_sample_combo_130

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `11.11%`
- CAGR: `1.74%`
- Sharpe: `0.966`
- Max drawdown: `-1.91%`
- Trades: `146`
- Fees total: `49.89`
- Funding total: `-101.46`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.1427523588337858`
- Median effective leverage: `0.05379518759169784`
- Min liquidation buffer: `699.3138185943067`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
