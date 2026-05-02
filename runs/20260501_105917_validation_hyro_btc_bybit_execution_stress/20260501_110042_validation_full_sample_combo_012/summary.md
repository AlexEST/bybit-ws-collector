# validation_full_sample_combo_012

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `2.94%`
- CAGR: `0.48%`
- Sharpe: `0.333`
- Max drawdown: `-2.43%`
- Trades: `175`
- Fees total: `53.45`
- Funding total: `-51.18`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.13673195311363273`
- Median effective leverage: `0.04986210006005534`
- Min liquidation buffer: `730.1579432080064`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
