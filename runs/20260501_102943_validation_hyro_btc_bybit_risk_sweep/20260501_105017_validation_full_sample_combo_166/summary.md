# validation_full_sample_combo_166

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `14.94%`
- CAGR: `2.31%`
- Sharpe: `0.906`
- Max drawdown: `-3.03%`
- Trades: `130`
- Fees total: `68.22`
- Funding total: `-148.84`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.2038279497525002`
- Median effective leverage: `0.07790003567967407`
- Min liquidation buffer: `489.40985071687095`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
