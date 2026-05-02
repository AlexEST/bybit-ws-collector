# validation_full_sample_combo_064

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.96%`
- CAGR: `0.95%`
- Sharpe: `0.919`
- Max drawdown: `-1.63%`
- Trades: `73`
- Fees total: `10.77`
- Funding total: `-73.35`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.053193581924095804`
- Median effective leverage: `0.024251804143092155`
- Min liquidation buffer: `1878.7260433842239`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
