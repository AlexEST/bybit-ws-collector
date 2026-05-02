# btc_ablation_full_sample_funding_cap_only

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `200.60%`
- CAGR: `18.02%`
- Sharpe: `0.727`
- Max drawdown: `-33.86%`
- Trades: `184`
- Fees total: `27206.25`
- Funding total: `-33742.50`

## Liquidation Safety

- Max effective leverage: `0.9999999793558758`
- Median effective leverage: `0.9999006755318621`
- Min liquidation buffer: `98.80000206441245`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
