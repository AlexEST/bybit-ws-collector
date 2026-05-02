# validation_full_sample_combo_014

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `5.02%`
- CAGR: `0.81%`
- Sharpe: `0.940`
- Max drawdown: `-1.06%`
- Trades: `102`
- Fees total: `17.53`
- Funding total: `-46.94`
- Mark fallback mode: `strict_skip_until_full_coverage`
- Requested start: `2019-12-23T00:00:00+00:00`
- Effective start: `2020-03-25T08:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.06428798936137185`
- Median effective leverage: `0.02898239597829656`
- Min liquidation buffer: `1554.3005062903103`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
