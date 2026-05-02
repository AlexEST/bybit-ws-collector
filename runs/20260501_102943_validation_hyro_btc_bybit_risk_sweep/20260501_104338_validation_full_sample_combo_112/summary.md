# validation_full_sample_combo_112

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `8.21%`
- CAGR: `1.30%`
- Sharpe: `0.873`
- Max drawdown: `-2.29%`
- Trades: `73`
- Fees total: `16.25`
- Funding total: `-101.09`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.07596609214645064`
- Median effective leverage: `0.036571184067221686`
- Min liquidation buffer: `1315.1767830417782`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
