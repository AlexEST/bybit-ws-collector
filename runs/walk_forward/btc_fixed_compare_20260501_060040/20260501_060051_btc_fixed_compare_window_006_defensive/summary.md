# btc_fixed_compare_window_006_defensive

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `8.84%`
- CAGR: `18.54%`
- Sharpe: `0.649`
- Max drawdown: `-19.90%`
- Trades: `13`
- Fees total: `1072.72`
- Funding total: `-6188.66`

## Liquidation Safety

- Max effective leverage: `0.9999932399999999`
- Median effective leverage: `0.9997658743804073`
- Min liquidation buffer: `98.8006760045698`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
