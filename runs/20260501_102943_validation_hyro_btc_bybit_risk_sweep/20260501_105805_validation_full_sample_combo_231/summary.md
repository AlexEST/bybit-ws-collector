# validation_full_sample_combo_231

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `22.35%`
- CAGR: `3.36%`
- Sharpe: `0.941`
- Max drawdown: `-4.58%`
- Trades: `106`
- Fees total: `72.23`
- Funding total: `-227.77`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.24590365832959063`
- Median effective leverage: `0.09985574297331237`
- Min liquidation buffer: `405.4633277410114`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
