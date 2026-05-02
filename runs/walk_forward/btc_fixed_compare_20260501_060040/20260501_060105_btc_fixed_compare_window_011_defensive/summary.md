# btc_fixed_compare_window_011_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `12.31%`
- CAGR: `25.95%`
- Sharpe: `0.893`
- Max drawdown: `-19.03%`
- Trades: `14`
- Fees total: `1160.52`
- Funding total: `19.95`

## Liquidation Safety

- Max effective leverage: `0.9999853811622157`
- Median effective leverage: `0.9998709691853953`
- Min liquidation buffer: `98.80146190514978`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
