# Mark Price Alignment

- Bars compared: `13924`
- Mean abs close diff: `0.01402014630476939`%
- P95 abs close diff: `0.05869508251898356`%
- P99 abs close diff: `0.10754237755838142`%
- Max abs close diff: `0.7644086413226845`%
- Bars with |close diff| > 0.10%: `180`
- Bars with |close diff| > 0.25%: `9`
- Bars with |close diff| > 0.50%: `2`

## Mark Price Limitation

Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, and some risk mechanics can depend on mark price in production. Before paper/live execution, add mark-price klines or mark-price replay.
