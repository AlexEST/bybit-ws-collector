# btc_fixed_compare_window_017_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `22.85%`
- CAGR: `51.18%`
- Sharpe: `1.809`
- Max drawdown: `-11.82%`
- Trades: `18`
- Fees total: `1497.52`
- Funding total: `-1741.38`

## Liquidation Safety

- Max effective leverage: `0.9999159039999999`
- Median effective leverage: `0.9997905926434869`
- Min liquidation buffer: `98.8084103072732`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
