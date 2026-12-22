# Audit 2026-12: pre-registration

Committed before any of the holdout data below was downloaded. No outcome in this file is known.

## What is being judged

1. The README claim that Donchian-4h has a "structural edge" on BTC and ETH.
2. Whether any of three alternatives improves on it.

Code: `src/research/audit_strategies.py`, run by `src/research/run_audit_holdout.py`.
Costs for every decision: 5 bps taker fee + 10 bps slippage per side + realized funding.
3 bps slippage is reported for information only.

| Configuration | Rule |
|---|---|
| A baseline BTC+ETH | Donchian 55, 3 ATR trail, daily MA200 regime (fixed regime code), equal weight |
| B baseline 6 assets | Same rule on BTC, ETH, SOL, XRP, DOGE, BNB, equal weight |
| C slow ensemble 6 assets | Average of Donchian 40/80/160, 5 ATR trail, MA200 regime |
| D tsmom ensemble 6 assets | Daily, mean sign of 30/90/180-day return, 40% volatility target per asset, max 1x, 20% no-trade band |

Why these three: B removes the choice of BTC+ETH, which was made after seeing the 2025-2026 result
of all six assets. C and D trade less per unit of exposure, because costs consume most of the gross
return of A. C was influenced by a BTC/ETH parameter grid, so its development result is biased upward.

## Development data (already seen)

Bybit, 2020-04 to 2026-05-04, Sharpe at decision costs: A 0.32, B 0.30, C 0.50, D 0.60.
No 95% interval excludes zero.

## Holdouts (not seen)

- **Forward**: Bybit, UTC days 2026-05-05 to 2026-12-21, indicators warmed on earlier data.
- **Backward**: Binance USD-M history of ETH, SOL, XRP, DOGE, BNB from listing + 200 days to the day
  before each asset's Bybit sleeve goes live. BTC is excluded because its Binance history was used before.

## Decision rules

- **R1** The edge of A is "supported" only if the 95% block-bootstrap interval of its Sharpe on all
  data pooled (backward + development + forward) lies above zero. Otherwise it is "not established".
- **R2** B, C or D is an improvement only if its Sharpe exceeds that of A in both holdouts **and** its
  pooled one-sided p-value is below 0.05 / 3.
- **R3** One evaluation. No parameter, asset, window or cost change afterwards. A bug fix is allowed
  only if disclosed together with the result before the fix.

## Known limits

- The forward window is 0.63 years, so the standard error of its annual Sharpe is about 1.26. It can
  contradict a claim but cannot confirm one.
- The six assets are survivors, chosen with hindsight. This favours every configuration.
- The backward window is dominated by the 2020-2021 bull market.
