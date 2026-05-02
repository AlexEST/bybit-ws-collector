# btc_fixed_compare_window_012_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `0.98%`
- CAGR: `1.96%`
- Sharpe: `0.212`
- Max drawdown: `-26.87%`
- Trades: `13`
- Fees total: `1180.46`
- Funding total: `-256.20`

## Liquidation Safety

- Max effective leverage: `0.9999851750972243`
- Median effective leverage: `0.9999075766033199`
- Min liquidation buffer: `98.80148251225567`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
