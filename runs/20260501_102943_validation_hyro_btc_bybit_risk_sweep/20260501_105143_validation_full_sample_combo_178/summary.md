# validation_full_sample_combo_178

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `16.53%`
- CAGR: `2.54%`
- Sharpe: `0.954`
- Max drawdown: `-2.76%`
- Trades: `146`
- Fees total: `76.22`
- Funding total: `-151.50`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.20547136144155573`
- Median effective leverage: `0.0781954051545106`
- Min liquidation buffer: `485.48582958917126`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
