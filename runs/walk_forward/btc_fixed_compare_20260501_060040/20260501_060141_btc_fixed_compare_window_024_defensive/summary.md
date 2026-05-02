# btc_fixed_compare_window_024_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `17.07%`
- CAGR: `37.00%`
- Sharpe: `1.850`
- Max drawdown: `-10.40%`
- Trades: `14`
- Fees total: `1160.54`
- Funding total: `-369.48`

## Liquidation Safety

- Max effective leverage: `0.9999837597504622`
- Median effective leverage: `0.9995403552659539`
- Min liquidation buffer: `98.80162405132877`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
