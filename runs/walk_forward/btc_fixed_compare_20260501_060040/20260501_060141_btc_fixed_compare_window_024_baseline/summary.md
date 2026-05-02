# btc_fixed_compare_window_024_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `14.81%`
- CAGR: `31.78%`
- Sharpe: `1.627`
- Max drawdown: `-10.40%`
- Trades: `15`
- Fees total: `1232.79`
- Funding total: `-391.06`

## Liquidation Safety

- Max effective leverage: `0.9999385276135776`
- Median effective leverage: `0.9993515406033346`
- Min liquidation buffer: `98.8061476165509`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
