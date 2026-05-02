# Mark Price Replay TODO

## Why Mark Price Matters

Current backtests use trade-price OHLC klines only. On Binance USD-M Futures, several real risk mechanisms depend on mark price rather than last trade price:

- stop triggers can behave differently when mark-price protections are enabled
- liquidation risk is driven by mark price and maintenance margin, not only trade-price candles
- intrabar trade-price spikes can overstate or understate true liquidation and stop-touch risk

## What Still Breaks Without Mark Price

- stop execution realism is incomplete for Binance-specific mark-trigger behavior
- liquidation safety remains an approximation
- adverse excursion and stop ordering can be biased when trade-price and mark-price diverge
- stress tests that look robust on trade-price candles may still fail under mark-price replay

## Next Phase Scope

Add mark-price-aware replay without changing alpha logic:

1. Download mark-price klines aligned to the execution timeframe.
2. Join trade-price bars and mark-price bars into a single replay dataset.
3. Let entry logic remain driven by trade-price breakout rules unless explicitly configured otherwise.
4. Evaluate stop triggers, liquidation checks and some risk overlays on mark-price bars.
5. Keep a clear separation between:
   - signal price
   - execution fill price
   - stop trigger price
   - liquidation reference price

## Likely Binance Endpoints

- USD-M Futures mark price klines endpoint
- existing standard kline endpoint for trade-price candles
- funding history endpoint already used in the framework
- exchange info endpoint for symbol metadata

## Engine Changes Needed

- extend data loaders to fetch and store mark-price klines locally
- add optional mark-price inputs to processed datasets
- update replay engine so stop and liquidation checks can reference mark highs/lows instead of trade highs/lows
- persist both trade-price and mark-price diagnostic columns in signals/reports
- re-run liquidation safety and execution stress on the mark-price-aware engine
