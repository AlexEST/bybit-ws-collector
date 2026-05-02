# btc_fixed_compare_window_021_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `16.83%`
- CAGR: `36.92%`
- Sharpe: `1.319`
- Max drawdown: `-9.63%`
- Trades: `15`
- Fees total: `1311.47`
- Funding total: `-1485.81`

## Liquidation Safety

- Max effective leverage: `0.9999054398285823`
- Median effective leverage: `0.9995244984165231`
- Min liquidation buffer: `98.80945691138893`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
