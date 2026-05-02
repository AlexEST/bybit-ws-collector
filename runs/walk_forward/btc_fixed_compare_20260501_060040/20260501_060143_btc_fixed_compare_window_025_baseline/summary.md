# btc_fixed_compare_window_025_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `23.73%`
- CAGR: `53.74%`
- Sharpe: `1.987`
- Max drawdown: `-10.93%`
- Trades: `15`
- Fees total: `1221.90`
- Funding total: `73.07`

## Liquidation Safety

- Max effective leverage: `0.9999646489310378`
- Median effective leverage: `0.9995008100119068`
- Min liquidation buffer: `98.80353523187044`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
