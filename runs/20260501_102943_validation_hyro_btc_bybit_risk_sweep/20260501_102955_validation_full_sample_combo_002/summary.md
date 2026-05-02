# validation_full_sample_combo_002

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.99%`
- CAGR: `0.96%`
- Sharpe: `0.977`
- Max drawdown: `-1.08%`
- Trades: `146`
- Fees total: `26.44`
- Funding total: `-51.76`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.08076808766749906`
- Median effective leverage: `0.02940455612195282`
- Min liquidation buffer: `1236.9127607189816`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
