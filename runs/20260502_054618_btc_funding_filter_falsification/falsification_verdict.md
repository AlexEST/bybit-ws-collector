# Funding-Percentile Filter — Falsification Verdict

**Run:** `runs/20260502_054618_btc_funding_filter_falsification/`
**Setup:** 7 scenarios × 4 periods × 2 slippages = 56 runs.
**Scenarios:**
- `control` — no filter
- `forward_p85_15` / `forward_p90_10` — block long when funding pct > P_high, short when < P_low (original hypothesis)
- `reverse_p85_15` / `reverse_p90_10` — INVERTED: block long when pct < P_low, short when pct > P_high (falsification: should be neutral or harmful if signal real)
- `random_p10` / `random_p20` — block each entry attempt randomly with prob p, fixed seed=42 (falsification: any matched entry reduction)

## Headline matrix (10 bps slippage column)

| Period | Control | Fwd p85/15 | Fwd p90/10 | Rev p85/15 | Rev p90/10 | Rand p10 | Rand p20 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **full_sample (n≈170)** PF | 1.18 | **1.35** | 1.20 | 1.18 | 1.17 | 1.09 | 1.25 |
| **full_sample** Return | 78% | **155%** | 81% | 60% | 65% | 31% | 102% |
| **full_sample** MaxDD | -34% | -32% | -32% | -41% | -40% | -41% | -32% |
| **is_2024 (n=17-18)** PF | 1.67 | 2.00 | **2.30** | 1.63 | 1.63 | 1.64 | 1.59 |
| **is_2024** Return | 13% | 16% | **19%** | 13% | 13% | 13% | 12% |
| **oos_2025 (n=11-12)** PF | 1.14 | **1.45** | **1.45** | **1.45** | **1.45** | 1.05 | 1.05 |
| **oos_2025_2026 (n=17-18)** PF | 1.70 | 2.00 | 2.02 | **2.04** | **2.04** | 1.57 | 1.56 |
| **oos_2025_2026** Return | 18% | 22% | 22% | **22%** | **22%** | 14% | 15% |

## Three honest readings of this matrix

### 1. Full-sample favors forward filter

On the long sample (2020-04 to 2026-05, ~170 trades), at 10 bps:
- Forward p85/15: PF **1.35** (best)
- Reverse p85/15: PF 1.18 (= control)
- Random p10: PF 1.09 (worse — too aggressive)
- Random p20: PF 1.25 (uncomfortably close to forward)

**This is the strongest evidence for the signal.** Forward beats reverse by 0.17 PF on n=154 trades — a meaningful gap.

### 2. OOS 2025+2026 is INCONCLUSIVE

On the cleanest OOS slice (n=17 trades), at 10 bps:
- Forward p85/15: PF 2.00, return 22%
- Forward p90/10: PF 2.02, return 22%
- **Reverse p85/15: PF 2.04, return 22%** — TIES the forward filters
- **Reverse p90/10: PF 2.04, return 22%** — TIES
- Random p10: PF 1.57
- Random p20: PF 1.56

**This is a falsification failure** — reverse should be neutral or harmful, not equal to forward. At n=17 we cannot distinguish "forward filter works" from "any 5% entry reduction at funding extremes works on this small sample." Both forward and reverse coincidentally drop the same number of losing trades from this 17-month window.

### 3. Random p20 contaminates the full-sample signal

Random p20 on full sample at 10 bps gets PF 1.25, return 102% — better than both reverse filters (PF 1.17-1.18) and close to forward p90/10 (PF 1.20). This means **the Donchian baseline has marginal trades whose generic removal helps**, and a chunk of "forward filter benefit" is plausibly attributable to this generic effect rather than the funding mechanism.

The forward p85/15 advantage over random p20 on full sample (1.35 vs 1.25, return 155% vs 102%) is the irreducible part — about half the headline improvement is generic, the other half is funding-specific. Smaller than the original report suggested.

## Verdict

| Claim | Status |
|---|---|
| "Forward filter beats control on full sample" | TRUE (PF 1.35 vs 1.18 at 10 bps, n=154) |
| "Forward filter beats reverse on full sample" | TRUE (PF 1.35 vs 1.18, gap = 0.17 over n=154) |
| "Forward filter beats random p20 on full sample" | TRUE but **margin shrinks to 1.35 vs 1.25** |
| "Forward filter beats reverse on OOS 2025+2026" | **FALSE** (TIE at PF 2.02-2.04, n=17) |
| "Forward filter beats random on OOS 2025+2026" | TRUE (PF 2.02 vs 1.56) |
| "Funding-percentile mechanism is the source of edge" | **NOT CONFIRMED** |

**This is not a clean falsification pass.** Two issues:

1. **OOS sample (n=17) is too small** to distinguish forward from reverse — both equally improve PF over control. Either the signal works in 2025-2026 *but symmetrically* (which contradicts the directional hypothesis), or we lack statistical power to discriminate.
2. **Random p20 on full sample (PF 1.25)** captures most of the "improvement", suggesting the Donchian baseline has generic entry-reduction benefit that contaminates the signal claim.

The directional funding-fade hypothesis would have predicted: forward >> reverse, with reverse ≈ random. We see this on the **long sample only**. We do NOT see it on OOS.

## What this means

- **Don't deploy funding-percentile filter as a validated edge.** The directional mechanism is not confirmed.
- **The full-sample improvement is partially real** but smaller than the initial 1.18→1.35 number once you subtract the random-block baseline (1.18→1.25). Net "directional funding effect" is on the order of PF +0.10 over n=154 — small enough to be at the edge of statistical noise.
- **OOS evidence is essentially symmetric** between forward and reverse, which is the opposite of what a real directional signal predicts.

## Decision

**Park the funding-percentile filter.** It is not falsified outright (full-sample shows non-zero forward-over-reverse gap), but it is not validated either (OOS shows symmetry, random captures most of the gain).

Treat it as one of:
- An interesting full-sample regularity that may not generalize.
- A *small* (~PF +0.10) directional effect that needs longer OOS to confirm — wait until 2026 has more data.

**Move on to next experiment.** Per pre-stated plan: WS-сборщик Bybit trades + CVD divergence base-rate test. Funding direction is closed for this challenge cycle.

Memory entry will record: "Funding-percentile filter on Donchian-4h: ambiguous — passes some falsification gates, fails OOS symmetry test. Do not re-test without new evidence (longer OOS or different strategy base)."

## Files

- Raw matrix: [summary.csv](summary.csv)
- 56 individual run dirs in this directory
- Smoke runs (single-run quick-check):
  - `runs/20260502_054559_btc_funding_reverse_p9010` — reverse smoke
  - `runs/20260502_054606_btc_random_block_p10` — random smoke
- Code: [src/backtest/risk.py](../../src/backtest/risk.py) `funding_percentile_blocks_side`, [src/backtest/engine.py](../../src/backtest/engine.py) random-block RNG
- Tests: [tests/test_funding_filter.py](../../tests/test_funding_filter.py), [tests/test_random_block_filter.py](../../tests/test_random_block_filter.py) (13 passed)
