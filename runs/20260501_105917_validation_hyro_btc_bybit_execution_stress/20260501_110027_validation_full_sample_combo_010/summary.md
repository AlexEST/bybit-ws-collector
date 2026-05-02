# validation_full_sample_combo_010

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.18%`
- CAGR: `0.67%`
- Sharpe: `0.474`
- Max drawdown: `-2.06%`
- Trades: `175`
- Fees total: `53.99`
- Funding total: `-51.42`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.13611765244581941`
- Median effective leverage: `0.05080501577480369`
- Min liquidation buffer: `733.4585707522706`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
