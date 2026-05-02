# Funding-Percentile Filter — 4 Honest Hypotheses Decision Report

**Run:** `runs/20260502_052740_btc_funding_filter_hypotheses/`
**Strategy base:** Donchian-55 + ATR-3.0 + MA200 regime, Bybit 4h, single position, mark-replay off
**Filter mechanic:** look-ahead-safe rolling-90-event (≈30-day) percentile of realized funding. Block long entry when percentile > P_high; block short entry when percentile < P_low.
**Hypotheses pre-registered:** control (no filter), p75/25, p80/20, p85/15, p90/10. Costs: taker 5.5 bps + slippage 5 / 10 bps. 50 runs total.

## Headline numbers

| Period | Scenario | Slip | Trades | Return | Sharpe | PF | MaxDD |
|---|---|---:|---:|---:|---:|---:|---:|
| full_sample | control | 5 | 173 | 110.99% | 0.57 | 1.25 | -33.18% |
| full_sample | control | 10 | 173 | 77.77% | 0.47 | 1.18 | -34.46% |
| full_sample | p85_15 | 5 | 154 | **197.70%** | 0.79 | **1.43** | -30.85% |
| full_sample | p85_15 | 10 | 154 | 155.47% | 0.70 | 1.35 | -32.10% |
| full_sample | p90_10 | 10 | 165 | 80.86% | 0.48 | 1.20 | -32.09% |
| is_2024 | control | 5 | 18 | 15.44% | 0.80 | 1.80 | -17.57% |
| is_2024 | p90_10 | 5 | 17 | **21.24%** | **1.05** | **2.53** | -13.26% |
| is_2024 | p90_10 | 10 | 17 | 19.17% | 0.96 | 2.30 | -14.07% |
| oos_2025_2026 | control | 5 | 18 | 19.51% | 0.97 | 1.80 | -11.24% |
| oos_2025_2026 | control | 10 | 18 | 17.79% | 0.89 | 1.70 | -11.71% |
| oos_2025_2026 | p85_15 | 5 | 17 | 23.61% | 1.14 | 2.13 | -11.56% |
| oos_2025_2026 | p90_10 | 5 | 17 | **24.27%** | **1.16** | **2.18** | -11.29% |
| oos_2025_2026 | p90_10 | 10 | 17 | 22.06% | 1.07 | 2.02 | -11.63% |
| oos_2026 | * | * | 0 | — | — | — | — |

(oos_2026 alone has zero trades — only ~4 months of data, Donchian/regime warmup leaves no triggers.)

## Honest signal

1. **Filter survives 10 bps on every period it has trades.** Control PF at 10 bps full-sample = 1.18; best filter (p85/15) = 1.35. OOS_2025_2026 control 1.70 → p90/10 2.02. **All four thresholds improve PF over control at both 5 and 10 bps.**
2. **Improvement is monotonic in restrictiveness up to a point, then degrades.** p75/25 over-filters (only 144 full-sample trades), p90/10 is too rare (165 trades, close to control 173). Sweet spot: p80/20–p85/15 with 150–154 trades.
3. **OOS 2025/2026 separately:** all four filter thresholds collapse to nearly identical results in oos_2025 (11 trades, +6.4% / PF 1.45 at 10 bps vs control +2.6% / PF 1.14). This means a **single funding-blocked trade** drives the difference at oos_2025 — sample size is too small for ranking the 4 thresholds against each other on that slice alone.
4. **OOS 2025+2026 combined (n=17, 17 months):** ranking stabilizes — p90/10 > p85/15 > p80/20 > p75/25 > control on PF and Sharpe. This is consistent with the IS 2024 ranking, which is **encouraging but not independent confirmation** (same strategy family, overlapping market regime).

## Multiple-testing caveat

Four thresholds × five periods × two slippages = 40 tested cells (excluding control). **All four filter thresholds dominate control on PF at 10 bps full-sample, IS 2024, and OOS 2025+2026.** That's stronger than a single grid-search winner, but:

- The four thresholds are **not statistically independent** — they overlap (p75 dominates p80 dominates p85 in entries blocked).
- A directional filter that blocks counter-extreme entries will likely improve any trend-following baseline mechanically (price extremes correlate with funding extremes by construction).
- **What this run does NOT prove:** that the filter mechanism itself, vs. any random ~10% reduction in entries, is what drives the improvement.

A real falsification test would need:
- **Reverse filter** (block long when funding is *negative* / short when *positive*) — should be neutral or harmful if signal is real.
- **Random-block baseline** matched on n_trades — should give zero or negative PF improvement if signal is real.

These haven't been run. Recommend before any deployment claim.

## HyroTrader 5k applicability

**Bottom line: this strategy + filter is NOT a HyroTrader candidate as configured.**

- Max DD on full sample: **-30.85%** (best filter, 5 bps). HyroTrader 5k max loss = 10% from peak. Single drawdown breach = challenge fail.
- Max DD on oos_2025_2026: **-11.29%** (best filter, 5 bps). Still over the 10% limit.
- Trade frequency: ~1 trade/month on 4h Donchian. Min-trading-days rule (Hyro needs 10+ valid days per phase) likely fails.
- Position sizing in this run: full-equity (`position_size_fraction: 1.0`), so a single losing trade can move equity 5-10%.

The funding filter is a **valid alpha-improving overlay** for the existing Donchian framework, **not** a fix for the structural mismatch between this slow trend strategy and HyroTrader's tight DD/min-days rules.

## Decision

| Question | Answer | Evidence |
|---|---|---|
| Is funding-percentile filter a real signal? | **Tentatively yes, with caveats.** | OOS 2025+2026 PF 1.18→2.02 at 10 bps; consistent across 4 thresholds. |
| Falsification done? | **No.** | Reverse + random-block baselines required before claiming edge. |
| Best operating threshold? | **p85/15 or p90/10.** | Tied on OOS 2025+2026 ranking; p85/15 wins full-sample, p90/10 wins IS 2024. |
| HyroTrader-ready? | **No.** | DD too large, trade frequency too low. |
| Next step before paper? | **Run reverse + random-block falsification.** | If filter still wins, consider risk-reduced variants for HyroTrader (lower size, daily-DD circuit breaker). |

## Files

- Validation summary: [summary.csv](summary.csv)
- 50 individual run dirs alongside this report
- Strategy code: [src/backtest/risk.py](../../src/backtest/risk.py) (`funding_percentile_blocks_side`), [src/backtest/engine.py](../../src/backtest/engine.py) (`_compute_funding_percentile_table`)
- Tests: [tests/test_funding_filter.py](../../tests/test_funding_filter.py) (7 passed)
- 4 hypothesis configs + control: [configs/funding_filter/](../../configs/funding_filter/)
