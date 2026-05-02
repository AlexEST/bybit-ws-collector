# btc_funding_stress_full_sample_defensive_combo_combo_005

- Symbol: `BTCUSDT`
- Timeframe: `4h`
- Total return: `137.77%`
- CAGR: `13.93%`
- Sharpe: `0.615`
- Max drawdown: `-35.58%`
- Trades: `178`
- Fees total: `21327.47`
- Funding total: `-49924.75`

## Liquidation Safety

- Max effective leverage: `0.999998741923544`
- Median effective leverage: `0.9998760900170576`
- Min liquidation buffer: `98.80012580780388`
- Trades with low liquidation buffer: `0`
- Trades that would touch liquidation approx: `0`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
