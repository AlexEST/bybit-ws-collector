# validation_full_sample_combo_167

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `14.47%`
- CAGR: `2.24%`
- Sharpe: `0.963`
- Max drawdown: `-3.02%`
- Trades: `106`
- Fees total: `44.62`
- Funding total: `-140.75`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.16430539121195156`
- Median effective leverage: `0.06379797746669165`
- Min liquidation buffer: `607.4227558473808`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
