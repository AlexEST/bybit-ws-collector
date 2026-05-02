# validation_full_sample_combo_041

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.89%`
- CAGR: `0.79%`
- Sharpe: `0.754`
- Max drawdown: `-1.11%`
- Trades: `155`
- Fees total: `36.87`
- Funding total: `-37.56`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.08992416619624394`
- Median effective leverage: `0.03942551660502938`
- Min liquidation buffer: `1110.8481204325797`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
