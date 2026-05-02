# btc_exec_stress_full_sample_baseline_combo_007

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `185.10%`
- CAGR: `17.08%`
- Sharpe: `0.685`
- Max drawdown: `-34.16%`
- Trades: `189`
- Fees total: `34566.46`
- Funding total: `-42046.11`

## Liquidation Safety

- Max effective leverage: `0.9999998221101117`
- Median effective leverage: `0.9998989621747507`
- Min liquidation buffer: `98.800017788992`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
