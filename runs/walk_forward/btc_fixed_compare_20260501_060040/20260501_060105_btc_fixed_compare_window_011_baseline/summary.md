# btc_fixed_compare_window_011_baseline

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `12.87%`
- CAGR: `27.20%`
- Sharpe: `0.911`
- Max drawdown: `-19.03%`
- Trades: `14`
- Fees total: `1176.57`
- Funding total: `8.57`

## Liquidation Safety

- Max effective leverage: `0.9999894462859701`
- Median effective leverage: `0.9998575579844875`
- Min liquidation buffer: `98.8010553825412`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
