# btc_fixed_compare_window_022_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-8.77%`
- CAGR: `-16.84%`
- Sharpe: `-0.610`
- Max drawdown: `-22.01%`
- Trades: `17`
- Fees total: `1282.90`
- Funding total: `-435.63`

## Liquidation Safety

- Max effective leverage: `0.9999469876273813`
- Median effective leverage: `0.9995290463127264`
- Min liquidation buffer: `98.80530151830793`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
