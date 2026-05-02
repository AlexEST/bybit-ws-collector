# Liquidation Safety

- Trades analyzed: `106`
- Max effective leverage: `0.06380835452301682`
- Median effective leverage: `0.022508406526255`
- Min liquidation buffer: `1565.992897349017`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
