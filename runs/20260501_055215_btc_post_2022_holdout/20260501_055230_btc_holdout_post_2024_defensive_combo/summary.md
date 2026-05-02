# btc_holdout_post_2024_defensive_combo

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `21.92%`
- CAGR: `16.10%`
- Sharpe: `1.065`
- Max drawdown: `-10.93%`
- Trades: `18`
- Fees total: `1517.13`
- Funding total: `-19.38`

## Liquidation Safety

- Max effective leverage: `0.9999838161690454`
- Median effective leverage: `0.9996703947605718`
- Min liquidation buffer: `98.80161840928751`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
