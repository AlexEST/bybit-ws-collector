# validation_full_sample_combo_103

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `9.95%`
- CAGR: `1.57%`
- Sharpe: `0.987`
- Max drawdown: `-2.14%`
- Trades: `106`
- Fees total: `29.27`
- Funding total: `-92.69`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.11519583544175475`
- Median effective leverage: `0.044333576604189226`
- Min liquidation buffer: `866.886937487961`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
