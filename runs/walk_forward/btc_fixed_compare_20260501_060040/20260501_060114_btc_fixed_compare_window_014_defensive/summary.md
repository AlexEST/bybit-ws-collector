# btc_fixed_compare_window_014_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `-3.24%`
- CAGR: `-6.40%`
- Sharpe: `-0.117`
- Max drawdown: `-14.70%`
- Trades: `15`
- Fees total: `1153.21`
- Funding total: `-599.20`

## Liquidation Safety

- Max effective leverage: `0.9999929605370277`
- Median effective leverage: `0.9998931778063033`
- Min liquidation buffer: `98.80070395125267`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
