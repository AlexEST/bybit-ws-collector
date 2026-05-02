# Liquidation Safety

- Trades analyzed: `175`
- Max effective leverage: `0.13673195311363273`
- Median effective leverage: `0.04986210006005534`
- Min liquidation buffer: `730.1579432080064`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
