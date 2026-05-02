# btc_exec_stress_full_sample_defensive_combo_combo_003

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `154.43%`
- CAGR: `15.10%`
- Sharpe: `0.652`
- Max drawdown: `-36.08%`
- Trades: `178`
- Fees total: `22785.82`
- Funding total: `-26307.25`

## Liquidation Safety

- Max effective leverage: `0.9999995902488854`
- Median effective leverage: `0.9998953477030675`
- Min liquidation buffer: `98.80004097512824`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
