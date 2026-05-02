# btc_funding_filter_falsification_is_2024_control_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `15.44%`
- CAGR: `15.45%`
- Sharpe: `0.797`
- Max drawdown: `-17.57%`
- Trades: `18`
- Fees total: `90.79`
- Funding total: `-87.46`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2024-01-01T00:00:00+00:00`
- Effective start: `2024-01-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9987900081322484`
- Median effective leverage: `0.9907527400481064`
- Min liquidation buffer: `98.9211457721743`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
