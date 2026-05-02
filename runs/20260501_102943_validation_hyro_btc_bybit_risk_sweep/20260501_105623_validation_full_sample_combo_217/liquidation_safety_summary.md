# Liquidation Safety

- Trades analyzed: `155`
- Max effective leverage: `0.35098229176059587`
- Median effective leverage: `0.16152664383363718`
- Min liquidation buffer: `283.71465907975136`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
