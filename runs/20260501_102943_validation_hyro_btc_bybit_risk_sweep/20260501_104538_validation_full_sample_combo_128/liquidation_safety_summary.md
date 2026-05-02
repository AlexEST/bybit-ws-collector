# Liquidation Safety

- Trades analyzed: `73`
- Max effective leverage: `0.07596609214645064`
- Median effective leverage: `0.036571184067221686`
- Min liquidation buffer: `1315.1767830417782`
- Trades with low liquidation buffer (< `10.0%`): `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
