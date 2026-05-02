# validation_full_sample_combo_227

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `21.70%`
- CAGR: `3.27%`
- Sharpe: `0.899`
- Max drawdown: `-4.67%`
- Trades: `120`
- Fees total: `80.50`
- Funding total: `-228.14`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.2444235802803189`
- Median effective leverage: `0.09905278072125687`
- Min liquidation buffer: `407.92582937094`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
