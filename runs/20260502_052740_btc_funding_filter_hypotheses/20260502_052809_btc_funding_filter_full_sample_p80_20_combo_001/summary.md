# btc_funding_filter_full_sample_p80_20_combo_001

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `168.08%`
- CAGR: `17.60%`
- Sharpe: `0.742`
- Max drawdown: `-28.71%`
- Trades: `150`
- Fees total: `1363.66`
- Funding total: `-1785.29`
- Mark fallback mode: `allow_last_fallback`
- Requested start: `2020-04-01T00:00:00+00:00`
- Effective start: `2020-04-01T00:00:00+00:00`
- Mark-price fallback bars: `0`

## Liquidation Safety

- Max effective leverage: `0.9999919058565704`
- Median effective leverage: `0.9978938285257852`
- Min liquidation buffer: `98.80080942089452`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
