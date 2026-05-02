# btc_ablation_full_sample_breakeven_plus_cooldown

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `177.90%`
- CAGR: `16.63%`
- Sharpe: `0.679`
- Max drawdown: `-35.70%`
- Trades: `184`
- Fees total: `25308.60`
- Funding total: `-39421.10`

## Liquidation Safety

- Max effective leverage: `0.9999989483559664`
- Median effective leverage: `0.9998945549744804`
- Min liquidation buffer: `98.80010516451395`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
