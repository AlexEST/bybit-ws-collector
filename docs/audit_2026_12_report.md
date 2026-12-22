# Audit 2026-12: results

Rules were committed in `96725d9` before the holdout data was downloaded: [prereg](audit_2026_12_prereg.md).

## Verdict

- **The published results were inflated by a lookahead bug.** The arithmetic reproduces exactly, but the
  daily regime filter saw prices up to 20 hours ahead.
- **R1: the edge of Donchian-4h on BTC+ETH is not established.** Pooled Sharpe 0.46, 95% interval -0.29 to 1.16.
- **R2: no alternative is accepted as an improvement.** None beat the baseline in the forward window.

## 1. The bug

`resample_ohlcv_from_close_time` used pandas' default bins on bar close times. The regime row stamped
D 00:00 therefore held the close of D 20:00. Fixed in `c32f72b`, with tests that alter future bars.
Daily-bar configurations were not affected.

Full history, 5 bps fee + 10 bps slippage:

| Asset | Return, published | Return, fixed | PF, published | PF, fixed |
|---|---:|---:|---:|---:|
| BTC | +77.8% | +54.6% | 1.18 | 1.15 |
| ETH | +34.5% | +3.7% | 1.13 | 1.02 |
| SOL | +120.8% | +60.6% | 1.21 | 1.13 |
| XRP | +102.4% | +27.6% | 1.28 | 1.09 |
| DOGE | -32.4% | -47.3% | 0.89 | 0.82 |
| BNB | -2.7% | -34.9% | 0.99 | 0.86 |

BTC+ETH at 0.20 size: return 33.4% -> 24.0%, CAGR 4.9% -> 3.6%, Sharpe 0.54 -> 0.42,
max drawdown -12.8% -> -13.2%, longest underwater 778 -> 877 days.

## 2. Other problems in the published evidence

- **The README headline for BTC (+110.99%) and ETH (+53.74%) is at 5 bps slippage**, not the 10 bps stated above the table.
- **The "17-month OOS" had about 9 months of trading.** Configs with `start: 2025-01-01` cut the
  history, so MA200 warmed up inside the window. First entries: ETH 2025-07-20, BTC 2025-08-10.
- **`walk_forward.py` has the same flaw.** Its 6-month test windows are shorter than the 200-day warm-up:
  0 trades with MA200 and 1-2 with MA150 in every window. Its output carries no information. Not fixed here.
- **BTC+ETH was chosen after seeing the 2025-2026 result of six assets**, so that window is not out-of-sample for the choice.
- **Profit is concentrated.** Without its five best trades BTC goes from +55% to -36%.

Both prop-firm gates still FAIL after the fix, with a cold or a warm start.

## 3. What held up

- An independent simulator agrees with the fixed engine trade by trade.
- Parameters 55 / 3 ATR are mid-range among their neighbours, not a cherry-picked peak.
- The engine ignores stops on the entry bar. On 5-minute data this affected 1 of 164 BTC trades.

## 4. Holdout, 5 bps fee + 10 bps slippage

Sharpe ratio:

| Configuration | Development | Backward 2020-22 | Forward 2026-05-05 to 12-21 | Pooled (95% interval) | Pooled p |
|---|---:|---:|---:|---:|---:|
| A baseline BTC+ETH | 0.32 | 0.17 | 1.34 | 0.46 (-0.29, 1.16) | 0.116 |
| B baseline 6 assets | 0.32 | 1.34 | 0.66 | 0.88 (0.06, 1.62) | 0.016 |
| C slow ensemble 6 assets | 0.51 | 2.07 | 1.01 | 1.11 (0.24, 1.92) | 0.007 |
| D tsmom ensemble 6 assets | 0.60 | 1.89 | 0.94 | 0.86 (-0.01, 1.67) | 0.027 |

- All four made money in the forward window (A +24.4%, C +18.0% at full size) while equal-weight buy and
  hold of the six assets lost 41%. A falling market suits a rule that can short, and 231 days cannot confirm an edge.
- B and C pass the p-value half of R2 (0.05 / 3 = 0.0167), but not the forward half. Their pooled result
  leans on the 2020-2021 altcoin bull market. On Bybit data alone C has a Sharpe of 0.55.
- At a true Sharpe of 0.46, about 18 years of data are needed for a 95% interval to exclude zero.

## 5. Recommendation

- Do not buy a prop-firm challenge on this evidence.
- If work continues, paper trade A and C side by side with rules fixed in advance, and measure real
  slippage: BTC returns +82% at 5 bps and +55% at 10 bps, so cost matters more than parameters.
- Do not tune further on this data. Every window up to 2026-12-21 is now used.

## Deviations and data notes

- Bybit returned error 10016 for old ETH klines. ETH bars before 2026-04-15 come from the stored file;
  111 overlapping bars matched exactly. For the other five assets the stored files matched the exchange in full.
- Development Sharpe of B and C differs from the pre-registration by 0.01-0.02 because the refetched SOL
  history starts 17 days earlier.

## Reproduce

```bash
python -m src.research.run_audit_holdout
python -m src.research.audit_diagnostics
```

Data: `data/raw/audit_2026_12/` (gitignored), Bybit and Binance public endpoints.
