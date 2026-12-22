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
  0 trades with MA200 and 1-2 with MA150 in every window. Its output carried no information. Fixed since, see section 6.
- **BTC+ETH was chosen after seeing the 2025-2026 result of six assets**, so that window is not out-of-sample for the choice.
- **Profit is concentrated.** Without its five best trades BTC goes from +55% to -36%.

Both prop-firm gates still FAIL after the fix, with a cold or a warm start (section 6).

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

## 6. Follow-up: indicator warm-up fixed

A run that starts later than its data now reads earlier history to warm the indicators and trades from the
first bar of the window. Metrics cover the window only. This applies to `run_backtest`, `validation`,
`walk_forward` and the prop-firm gates. No config was edited. "Before" below is the code at `f153caa`,
which already has the lookahead fix, so the difference is the warm-up alone.

**Walk-forward**, BTC, 8 test windows 2022-2025, 4 bps fee + 2 bps slippage (optimistic costs):

| | Before | After |
|---|---:|---:|
| Trades | 13 | 127 |
| Return | +31.0% | +30.4% |
| Sharpe | 0.77 | 0.38 |
| Profit factor | 2.71 | 1.12 |
| Max drawdown | -13.2% | -46.4% |

The similar return is a coincidence: single windows moved by up to 34 points. Half of the windows are positive.

**Six assets, 2025-01-01 to 2026**, 5 bps fee + 10 bps slippage:

| Asset | Trades, before | Return, before | PF, before | Trades, after | Return, after | PF, after |
|---|---:|---:|---:|---:|---:|---:|
| BTC | 17 | +21.8% | 2.02 | 35 | +8.4% | 1.20 |
| ETH | 17 | +21.6% | 1.57 | 33 | +45.6% | 1.52 |
| SOL | 24 | -5.9% | 0.89 | 38 | +17.5% | 1.17 |
| XRP | 20 | +0.2% | 1.01 | 36 | +20.1% | 1.27 |
| DOGE | 28 | -29.1% | 0.61 | 39 | -11.3% | 0.90 |
| BNB | 27 | -3.1% | 0.94 | 49 | -22.9% | 0.71 |

- **The reason for choosing BTC+ETH is gone.** SOL and XRP were rejected for failing this window. With a warm
  start both are positive and both beat BTC. This is not evidence of an edge on SOL or XRP: 36-38 trades each,
  on data already seen.
- **Gates still FAIL, each on profit factor only.** Hyro: PF 1.84 -> 1.58 (needs 1.6), trades 34 -> 68; before,
  it failed on return instead. CFT: PF 1.25 -> 1.31; its trading-day condition now passes.
- **BTC baseline from 2024**: return +24.0% -> +14.2%, Sharpe 1.17 -> 0.60, max drawdown -10.9% -> -22%.
- Full-history BTC changes from 164 trades and +54.6% to 165 and +53.0%, because the data starts 7 days before
  the config does. Section 1 uses the config start as the first bar and is unchanged. The verdict and the
  holdout table are unchanged too: the holdout does not use this code.

## 7. Follow-up: fixed WFO counted most periods twice

`configs/walk_forward/btc_fixed_strategy_compare.yaml` steps 3 months with 6-month tests. The totals compounded all
25 overlapping windows: 27,344 rows for 14,192 distinct bars. They now stitch only the 13 windows that do not
overlap, which cover the same bars once. `windows.csv` marks them in `in_oos_total`. Per-window rows and win counts
are unchanged.

2019-09 to 2026-02, 4 bps fee + 2 bps slippage (optimistic costs):

| | Baseline, before | Baseline, after | Defensive, before | Defensive, after |
|---|---:|---:|---:|---:|
| Total return | +254.4% | +104.2% | +260.2% | +105.9% |
| Sharpe | 0.50 | 0.53 | 0.52 | 0.55 |
| Max drawdown | -48.4% | -35.9% | -50.5% | -35.2% |
| Trades | 358 | 181 | 338 | 171 |

- Check: one continuous baseline run over the same period returns +109.6% with 180 trades, Sharpe 0.54 and
  drawdown -35.9%.
- The other 12 windows, shifted by 3 months, compound to +73.6% (baseline) and +75.0% (defensive).
- Defensive still has no clear advantage: +1.7 points in total, and 11 wins, 6 losses and 8 ties over windows that overlap.
- `stitch_oos_results` now raises an error on overlapping windows. `walk_forward.py` never produced any, so its
  results do not change.

## 8. Follow-up: other README claims re-checked

Re-run on the fixed code when the README was rewritten:

- **Confirmed:** Donchian-1d (CAGR 3.45%, Sharpe 0.52, drawdown -10.67%), Bollinger reversion (profit factor 0.71 and
  0.96), and the HyroTrader presets (0% full pass rate in 71 windows, target not reached in every one).
- **Funding filter still fails its falsification test.** 2025-2026: filter +7.0% and +4.5%, reversed filter +12.0% and
  +12.2%, no filter +8.4%. On the full history the 85/15 filter leads (+95.8% against +53.0%), but 90/10 does not (+42.1%).
- **Wrong: "131 days underwater" for Donchian-1d.** It is 788 days, from 2024-03-04 to the end of the data.
- **Wrong: an account live since 2020 would have breached the prop-firm limits.** Its lowest equity was 4,900 USDT, above the
  4,500 floor. An account opened at the June 2022 peak would have breached, with a loss of 13%.

Not re-run: the intraday strategies and the CVD test. They do not use the regime filter or the warm-up code.

## Deviations and data notes

- Bybit returned error 10016 for old ETH klines. ETH bars before 2026-04-15 come from the stored file;
  111 overlapping bars matched exactly. For the other five assets the stored files matched the exchange in full.
- Development Sharpe of B and C differs from the pre-registration by 0.01-0.02 because the refetched SOL
  history starts 17 days earlier.

## Reproduce

```bash
python -m src.research.run_audit_holdout
python -m src.research.audit_diagnostics
# section 6
python -m src.research.walk_forward --config configs/validation/btc_walk_forward.yaml
python -m src.research.validation --config configs/validation/multi_asset_donchian_4h.yaml
python -m src.research.validation --config configs/validation/multi_asset_donchian_4h_extended.yaml
python -m src.research.validation --config configs/validation/btc_post_2022_holdout.yaml
# section 7
python -m src.research.fixed_wfo_compare --config configs/walk_forward/btc_fixed_strategy_compare.yaml
# section 8 (audit_diagnostics covers Donchian-1d and the equity low)
python -m src.research.validation --config configs/validation/btc_funding_filter_falsification.yaml
python -m src.research.run_bollinger_reversion --config configs/multi_asset/btc_br_4h_bybit.yaml
python -m src.research.run_bollinger_reversion --config configs/multi_asset/eth_br_4h_bybit.yaml
python -m src.challenge.run_hyro_backtest --config configs/hyrotrader/btc_bybit_hyro_5k_balanced.yaml
```

Data: `data/raw/audit_2026_12/` (gitignored), Bybit and Binance public endpoints.
