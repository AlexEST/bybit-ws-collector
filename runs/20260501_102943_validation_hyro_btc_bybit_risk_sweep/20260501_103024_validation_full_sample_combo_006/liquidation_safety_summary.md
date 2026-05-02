# Liquidation Safety

- Trades analyzed: `130`
- Max effective leverage: `0.0804233565237662`
- Median effective leverage: `0.028971895340132805`
- Min liquidation buffer: `1242.219876046191`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
