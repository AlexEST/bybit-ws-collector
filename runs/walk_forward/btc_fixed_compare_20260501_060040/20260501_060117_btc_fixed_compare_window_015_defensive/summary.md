# btc_fixed_compare_window_015_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `15.95%`
- CAGR: `34.19%`
- Sharpe: `1.352`
- Max drawdown: `-10.28%`
- Trades: `10`
- Fees total: `898.27`
- Funding total: `-693.10`

## Liquidation Safety

- Max effective leverage: `0.9999948443832019`
- Median effective leverage: `0.9999490210618684`
- Min liquidation buffer: `98.80051556433786`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
