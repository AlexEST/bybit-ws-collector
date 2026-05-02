# validation_full_sample_combo_008

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `4.22%`
- CAGR: `0.68%`
- Sharpe: `0.834`
- Max drawdown: `-1.35%`
- Trades: `90`
- Fees total: `10.21`
- Funding total: `-56.07`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.05431737137273524`
- Median effective leverage: `0.017659835648077195`
- Min liquidation buffer: `1839.8316529086546`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
