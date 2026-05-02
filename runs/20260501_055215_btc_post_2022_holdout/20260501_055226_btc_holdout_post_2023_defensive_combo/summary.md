# btc_holdout_post_2023_defensive_combo

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `47.43%`
- CAGR: `18.13%`
- Sharpe: `0.896`
- Max drawdown: `-22.01%`
- Trades: `53`
- Fees total: `4982.32`
- Funding total: `-1961.11`

## Liquidation Safety

- Max effective leverage: `0.9999719427322046`
- Median effective leverage: `0.999614293625652`
- Min liquidation buffer: `98.80280580550277`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
