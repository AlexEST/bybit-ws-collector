# Binance USD-M Futures Trend Research Framework

Transparent Python research framework for BTCUSDT trend-following backtests on Binance USD-M Futures and Bybit linear futures using only public market-data endpoints.

## Scope

- Market: Binance USD-M Futures
- Symbol: `BTCUSDT`
- Research only: no live trading, no API keys
- Research period: `2019-09-01` to latest available data
- Strategy family in scope: current BTC Donchian + ATR trend-following only
- No live trading, no new alpha signals, no multi-symbol portfolio in this stage

## Implemented

- public Binance Futures kline and funding download
- public Binance Futures mark-price kline download
- public Bybit linear kline, funding and mark-price kline download
- local raw-data storage
- transparent bar-by-bar backtester
- fee, slippage, funding and stop-execution modeling
- parameter sweep
- robustness validation
- walk-forward optimization
- attribution diagnostics
- anti-overfit validation for frozen baseline vs frozen defensive combo
- execution and funding stress tests
- liquidation/leverage safety diagnostics
- HyroTrader-style two-step challenge simulator (research-only)
- run artifacts: metrics, trades, equity curves, plots, signal tables and markdown summaries

## Research Results Summary (as of 2026-05)

> **Correction, 2026-12-22.** Every 4h Donchian number in this section was produced with a lookahead bug in the
> daily regime filter and is too high. After the fix, BTC returns +54.6% and ETH +3.7% at 10 bps slippage
> (the +110.99% and +53.74% below are also at 5 bps, not 10). The "structural edge confirmed" verdict is
> withdrawn: the edge is not established. The 2025-2026 OOS rows also lost about 7 months to indicator warm-up;
> with that fixed SOL and XRP both beat BTC there, so "BTC+ETH-specific" is withdrawn as well.
> See [docs/audit_2026_12_report.md](docs/audit_2026_12_report.md).

Honest summary of strategies tested through the research arc. All tests used realistic Bybit costs (taker 5 bps + slippage 10 bps) with pre-registered gates committed before running, and were honored on failure (no parameter iteration after a gate result).

### Single-strategy backtests on BTC and BTC+ETH

| Strategy | Universe | Period | Result | Status |
|---|---|---|---|---|
| **Donchian-4h baseline** | BTC | 2020–2026 | +110.99% / PF 1.25 / MaxDD −33% | ✓ structural edge confirmed |
| **Donchian-4h baseline** | ETH | 2020–2026 | +53.74% / PF 1.20 / MaxDD −50% | ✓ structural edge confirmed |
| Donchian-4h baseline | SOL | 2021–2026 | OOS 2025 −16% / PF 0.63 | ✗ OOS fail |
| Donchian-4h baseline | XRP | 2020–2026 | OOS 2025+2026 +1% / PF 1.01 | ✗ OOS fail (deceptive IS+90%) |
| Donchian-4h baseline | DOGE | 2021–2026 | full −32% / PF 0.89 / MaxDD −71% | ✗ broken |
| Donchian-4h baseline | BNB | 2021–2026 | flat both periods (PF ≈ 1.00) | ✗ no edge |
| Donchian-1d (alt timeframe) | BTC+ETH | 2020–2026 | CAGR 3.45% / MaxDD −10.67% / Sharpe 0.52 | ≈ comparable, not better than 4h |
| Asian session breakout | BTC intraday | 2024 | return −3.87% / PF 0.91 | ✗ broken |
| EMA pullback trend | BTC intraday | 2024 | return −5.85% / PF 0.78 | ✗ broken |
| VWAP mean reversion | BTC intraday | 2024 | return −8.40% / PF 0.19 | ✗ broken |
| ORB + sniper + ATR filter | BTC intraday | 2024 | return −0.66% / PF 0.98 | ✗ flat, no edge |
| Funding-percentile filter (forward) | BTC Donchian | OOS | reverse = forward on OOS | ✗ ambiguous (failed falsification) |
| **Bollinger reversion (BB 20, 2)** | BTC+ETH 4h | 2020–2026 | BTC PF 0.71 / MaxDD −33% · ETH PF 0.96 | ✗ structurally broken on crypto perps |
| **CVD divergence base-rate test** | live Bybit trades | 3 days, n=38 swings | lift −21% vs random | ✗ clean falsification |

**Verdict: only Donchian-4h on BTC and ETH passes the structural-edge bar.** SOL/XRP/DOGE/BNB all fail OOS at identical parameters — strategy is BTC+ETH-specific, not "crypto in general".

### BTC+ETH risk-reduced portfolio: project's best benchmark

Same Donchian-4h strategy, run on BTC + ETH simultaneously at `position_size_fraction=0.20` each (total exposure 0.40), per-trade risk cap 1.5%, mandatory stop. **Full-history (2020-04 → 2026-05, 6 years):**

| Metric | Value |
|---|---:|
| Total return | +33.42% |
| CAGR | +4.85% |
| Sharpe (annualized) | 0.542 |
| Max drawdown | **−12.81%** (2023-06-18) |
| Longest underwater stretch | **~778 days (>2 years)** |
| 2021 (bull year) | **−4.73% / PF 0.79** (LOSING) |
| Total trades | 307 (BTC 173, ETH 134) |
| Profit factor | 1.282 |

Year-by-year shows the strategy depends on trend persistence: it makes most of its money in 2024-2025 trends, gets whipsawed in choppy 2021 and 2023.

### Prop-firm challenge gate tests

Two pre-registered single-shot tests under different rule sets, identical strategy at risk-reduced sizing:

**HyroTrader 5K (trailing 5% daily DD, 10% max loss, +10% target):**
- 5 of 6 conditions PASS (0 daily-DD breaches, 0 max-loss breaches, PF 1.81, MaxDD −5.44%, 36 trades)
- 1 condition FAIL: return +9.50% (missed +10% target by 0.5pp over 17 months OOS)
- Per pre-registration: FAIL

**CFT 5K 2-Phase (static 10% max DD, +8% then +5% targets):**
- Phase 1 (+8%) reached 2025-11-21, Phase 2 (+5%) reached 2026-02-05
- 0 max-DD breaches, 0 daily-DD breaches
- Worst-ever equity $4,943 vs $4,500 floor (never close to breach)
- 13 trading days in Phase 1, 8 in Phase 2 (well above 5-day minimum)
- **Strategy structurally PASSES CFT challenge mechanics on backtest.**
- 1 condition FAIL: combined PF over path-to-targets = 1.28 < self-imposed 1.6 quality gate
- Per pre-registration: FAIL

**Outcome: legitimately AMBIGUOUS, not closed.** The CFT result demonstrates the strategy clears prop-firm challenge mechanics on this OOS slice. The PF gate was a self-imposed quality bar that wasn't reached. Critical caveat: max DD of −12.81% in 2023 (visible in full-history) WOULD have breached both rules if we'd been live since 2020. OOS 2025+2026 was a relatively favorable window.

### Improvement attempts (mean-reversion overlay, alt-coin extension, alt timeframe)

- **Bollinger reversion as standalone or overlay**: pre-registered FAIL on 3 of 6 conditions by huge margins. PF 0.71 BTC. Direction CLOSED. Combined Donchian+MR portfolio test cancelled.
- **Universe extension (XRP/DOGE/BNB)**: all 3 fail individual asset gate. 4 of 6 tested alts fail same OOS test. Donchian-4h does not generalize.
- **Daily timeframe variant (Donchian-20)**: comparable, not materially better. Shorter underwater (131 days vs 778) but lower CAGR and weaker OOS performance.

### Honest conclusion

OHLCV+TA research queue on BTC+ETH 4h is **structurally saturated**:

- Donchian-trend on BTC+ETH is the only validated alpha.
- Parameter variations and asset extensions don't escape the structural ceiling (Sharpe ~0.5, CAGR 3-5%, max DD 10-13%).
- Mean-reversion (canonical BB) doesn't work on crypto perps at this granularity.
- CVD divergence on aggregated 1-min trades doesn't predict swings (lift −21% vs random).

**Project's best strategy** = BTC+ETH risk-reduced Donchian-4h. Passes CFT challenge mechanics on OOS backtest. Real-money deployment is a **business-plane decision** with material risk: full-history max DD breaches the 10% rule, OOS-only validation depends on the favorable 2025-2026 window not being repeated by a 2021/2023-style chop period.

### Legitimate next steps (NOT yet executed)

1. **Paper trading the BTC+ETH risk-reduced benchmark on live Bybit data for 1-2 months.** Lowest cost, highest information value. Binary signal whether current regime is favorable or not.
2. **Market-neutral pair trading on BTC/ETH ratio** as a structurally different paradigm. Funding costs are the main risk; needs separate pre-registered test.
3. **Fundamentally new data sources** (order flow / cross-exchange basis / on-chain flows) — multi-week infra projects, not improvements of the existing strategy.

Detailed memory entries in `C:\Users\Alex\.claude\projects\e--01-CODE-01-TRADING-BINANCE-STRATEGY-RESEARCH\memory\` track each closed direction with anti-iteration rules.

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Fetch Data

4H klines from `2019-09-01` to latest available:

```bash
python -m src.data.fetch_klines --symbol BTCUSDT --interval 4h --start 2019-09-01
```

Funding history from `2019-09-01` to latest available:

```bash
python -m src.data.fetch_funding --symbol BTCUSDT --start 2019-09-01
```

Outputs:

- `data/raw/klines/BTCUSDT_4h.csv`
- `data/raw/klines/BTCUSDT_exchange_info.json`
- `data/raw/funding/BTCUSDT_funding.csv`

Mark-price klines (4H) from `2019-09-01` to latest available:

```bash
python -m src.data.fetch_mark_klines --symbol BTCUSDT --timeframes 4h --start 2019-09-01
```

Output:

- `data/raw/mark_klines/BTCUSDT_4h.csv`

Bybit linear futures data (public, no API keys):

```bash
python -m src.data.bybit.fetch_bybit_klines --symbol BTCUSDT --timeframes 4h,1d --start 2019-12-23
python -m src.data.bybit.fetch_bybit_mark_klines --symbol BTCUSDT --timeframes 4h --start 2019-12-23
python -m src.data.bybit.fetch_bybit_funding --symbol BTCUSDT --start 2019-12-23
python -m src.reports.bybit_data_coverage --symbol BTCUSDT --timeframe 4h
```

Outputs:

- `data/raw/bybit/klines/BTCUSDT_4h.csv`
- `data/raw/bybit/klines/BTCUSDT_1d.csv`
- `data/raw/bybit/mark_klines/BTCUSDT_4h.csv`
- `data/raw/bybit/funding/BTCUSDT_funding.csv`
- `data/raw/bybit/instruments/BTCUSDT_linear.json`
- `runs/bybit_data_coverage_.../bybit_data_coverage.csv`

## Baseline Backtest

Baseline config: [configs/btc_donchian_4h.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/btc_donchian_4h.yaml>)

```bash
python -m src.backtest.run_backtest --config configs/btc_donchian_4h.yaml
```

Defensive config:

```bash
python -m src.backtest.run_backtest --config configs/btc_donchian_4h_defensive.yaml
```

Bybit research candidate config:

```bash
python -m src.backtest.run_backtest --config configs/frozen/btc_baseline_bybit_hyro_candidate.yaml
```

Each run saves:

- `metrics.json`
- `trades.csv`
- `equity_curve.csv`
- `signals.csv`
- `funding_ledger.csv`
- `trade_attribution.csv`
- `attribution_summary.json`
- `liquidation_safety.csv`
- `liquidation_safety_summary.json`
- `summary.md`

## Frozen Configs

Frozen candidate configs for anti-overfit validation:

- [configs/frozen/btc_baseline_frozen.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_baseline_frozen.yaml>)
- [configs/frozen/btc_defensive_combo_frozen.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_defensive_combo_frozen.yaml>)
- [configs/frozen/btc_baseline_realistic_costs.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_baseline_realistic_costs.yaml>)
- [configs/frozen/btc_defensive_realistic_costs.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_defensive_realistic_costs.yaml>)
- [configs/frozen/btc_baseline_mark_replay.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_baseline_mark_replay.yaml>)
- [configs/frozen/btc_baseline_mark_replay_strict.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_baseline_mark_replay_strict.yaml>)
- [configs/frozen/btc_baseline_mark_replay_strict_explicit.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_baseline_mark_replay_strict_explicit.yaml>)
- [configs/frozen/btc_baseline_bybit_hyro_candidate.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_baseline_bybit_hyro_candidate.yaml>)

These are immutable snapshots for holdout and rolling OOS comparison. Defensive combo was created after diagnosing 2022, so better 2022 behavior is not independent evidence of edge. The real checks are post-2022 holdout and fixed rolling OOS comparison.

Optimistic configs are useful for internal research decomposition. Realistic-cost configs are the primary reference for decision making. Do not plan paper/live rollout using 0 bps slippage assumptions.

## Parameter Sweep

```bash
python -m src.research.sweep --config configs/sweeps/btc_donchian_grid.yaml
```

## Validation And Anti-Overfit

Robustness validation:

```bash
python -m src.research.validation --config configs/validation/btc_robustness.yaml
```

Breakeven sensitivity:

```bash
python -m src.research.validation --config configs/validation/btc_breakeven_sensitivity.yaml
```

Post-2022 holdout:

```bash
python -m src.research.validation --config configs/validation/btc_post_2022_holdout.yaml
```

Execution stress:

```bash
python -m src.research.validation --config configs/validation/btc_execution_stress.yaml
```

Funding stress:

```bash
python -m src.research.validation --config configs/validation/btc_funding_stress.yaml
```

Mark replay comparison:

```bash
python -m src.research.validation --config configs/validation/btc_mark_replay_comparison.yaml
```

Stop execution stress:

```bash
python -m src.research.validation --config configs/validation/btc_stop_execution_stress.yaml
```

Strict mark replay comparison:

```bash
python -m src.research.validation --config configs/validation/btc_mark_replay_strict_comparison.yaml
```

Defensive ablation:

```bash
python -m src.research.validation --config configs/validation/btc_defensive_ablation.yaml
```

Hyro validation sweeps:

```bash
python -m src.research.validation --config configs/validation/hyro_btc_bybit_risk_sweep.yaml
python -m src.research.validation --config configs/validation/hyro_btc_bybit_execution_stress.yaml
python -m src.research.validation --config configs/validation/hyro_btc_bybit_daily_dd_modes.yaml
python -m src.research.validation --config configs/validation/hyro_btc_bybit_phase_rules.yaml
```

Outputs under `runs/...` now include:

- `summary.csv`
- config-specific alias summary such as `post_2022_holdout_summary.csv`, `execution_stress_summary.csv`, `funding_stress_summary.csv`, `ablation_summary.csv`, `mark_replay_comparison.csv`, `stop_execution_stress.csv`
- config-specific alias summary such as `post_2022_holdout_summary.csv`, `execution_stress_summary.csv`, `funding_stress_summary.csv`, `ablation_summary.csv`, `mark_replay_comparison.csv`, `stop_execution_stress.csv`, `strict_mark_replay_comparison.csv`
- `scenario_summary.csv`
- `period_summary.csv`
- `config_summary.csv`
- `summary.md`
- `heatmaps/` for execution stress when fee/slippage grids are present

## Baseline Vs Defensive Trade Comparison

Compare completed baseline and defensive runs:

```bash
python -m src.reports.trade_compare \
  --baseline-run runs/<baseline_run> \
  --defensive-run runs/<defensive_run>
```

Outputs:

- `trade_compare.csv`
- `trade_compare_summary.json`
- `summary.md`

This report is intended to answer whether defensive improvement comes from many trades or only a few, how many losing trades were saved, and how often breakeven cuts large winners.

Reconciliation report linking trade-level and equity-level deltas:

```bash
python -m src.reports.strategy_reconcile \
  --baseline-run runs/<baseline_run> \
  --defensive-run runs/<defensive_run>
```

Outputs:

- `reconciliation.csv`
- `reconciliation_summary.json`
- `summary.md`

## Fixed Rolling WFO Comparison

Fixed frozen-vs-frozen rolling OOS comparison without optimization:

```bash
python -m src.research.fixed_wfo_compare --config configs/walk_forward/btc_fixed_strategy_compare.yaml
```

Test windows may overlap. Total OOS return, Sharpe and drawdown use only the windows marked `in_oos_total` in
`windows.csv`, so each period counts once.

Outputs under `runs/walk_forward/...`:

- `windows.csv`
- `baseline_oos_equity.csv`
- `defensive_oos_equity.csv`
- `comparison_summary.json`
- `summary.md`
- `plots/baseline_vs_defensive_oos_equity.png`
- `plots/baseline_vs_defensive_drawdown.png`

## Liquidation Safety

Regenerate liquidation/leverage diagnostics for an existing run:

```bash
python -m src.reports.liquidation_safety --run runs/<run_dir>
```

Outputs:

- `liquidation_safety.csv`
- `liquidation_safety_summary.json`
- `liquidation_safety_summary.md`

Winner preservation report from a completed trade-compare run:

```bash
python -m src.reports.winner_preservation \
  --trade-compare runs/<compare_run>/trade_compare.csv
```

Outputs:

- `winner_preservation.csv`
- `winner_preservation_summary.json`
- `summary.md`

Cost-aware ranking from execution stress:

```bash
python -m src.research.cost_aware_ranking \
  --stress runs/<execution_stress_run>/execution_stress_summary.csv
```

Outputs:

- `cost_aware_ranking.csv`
- `summary.md`

Slippage break-even analysis:

```bash
python -m src.reports.slippage_breakeven \
  --stress runs/<execution_stress_run>/execution_stress_summary.csv
```

Outputs:

- `slippage_breakeven.csv`
- `summary.md`

Realistic-cost full-sample baseline and defensive runs:

```bash
python -m src.backtest.run_backtest --config configs/frozen/btc_baseline_realistic_costs.yaml
python -m src.backtest.run_backtest --config configs/frozen/btc_defensive_realistic_costs.yaml
```

Last vs mark alignment diagnostics:

```bash
python -m src.reports.mark_price_alignment --symbol BTCUSDT --timeframe 4h
```

Stop trigger diff between last-replay and mark-stop-replay runs:

```bash
python -m src.reports.stop_trigger_diff \
  --last-run runs/<last_replay_run> \
  --mark-run runs/<mark_replay_run>
```

Top delta trade audit:

```bash
python -m src.reports.top_delta_trade_audit \
  --stop-diff runs/<stop_diff_run>/stop_trigger_diff.csv \
  --top 20
```

Mark coverage audit:

```bash
python -m src.reports.mark_coverage_audit \
  --symbol BTCUSDT \
  --timeframe 4h \
  --run runs/<mark_replay_run>
```

Candidate decision report:

```bash
python -m src.reports.candidate_decision \
  --baseline-run runs/<baseline_realistic_run> \
  --mark-run runs/<mark_replay_run> \
  --execution-stress runs/<execution_stress_run>/execution_stress_summary.csv \
  --slippage-breakeven runs/<slippage_breakeven_run>/slippage_breakeven.csv
```

Strict candidate decision gate:

```bash
python -m src.reports.candidate_decision \
  --baseline-run runs/<baseline_realistic_same_strict_period> \
  --mark-run runs/<strict_mark_replay_run> \
  --execution-stress runs/<execution_stress_run>/execution_stress_summary.csv \
  --slippage-breakeven runs/<slippage_breakeven_run>/slippage_breakeven.csv \
  --strict-mark-coverage-required true
```

## Risk Overlays In Scope

- `risk.volatility_target_atr_pct`
- `risk.min_trade_scale`
- `risk.max_abs_funding_rate`
- `risk.cooldown_bars_after_loss`
- `risk.break_even_after_mfe_pct`
- `risk.break_even_apply_to`
- `risk_overlays.breakeven.enabled`
- `risk_overlays.breakeven.apply_to_long`
- `risk_overlays.breakeven.apply_to_short`
- `risk_overlays.breakeven.trigger_mfe_r`
- `risk_overlays.breakeven.lock_profit_r`
- `risk_overlays.breakeven.min_bars_before_activation`
- `execution.funding_multiplier`

## No Lookahead Rules

- Donchian breakout uses `rolling(...).max().shift(1)` and `rolling(...).min().shift(1)`.
- ATR trailing stop updates from `atr_lagged`, not current-bar ATR.
- Daily regime is built from already closed higher-timeframe bars and joined with backward `merge_asof`.
- Exit logic runs before new entries inside the same bar.
- Funding multiplier changes only funding cash flow. It does not change signals or regime state.

## Modeling Assumptions

- single symbol, one open position at a time
- position size = `equity * position_size_fraction * leverage / fill_price`
- funding is applied at `funding_time` when a position is open
- funding timing is precise for `4h` and `8h`
- for `12h` and `1d`, funding vs stop ordering is ambiguous without lower-timeframe replay
- liquidation is still an approximation, not a full Binance engine replica
- mark-replay mode currently supports mark trigger source for stops/liquidation while keeping alpha logic unchanged

## Mark Price Data

Use public Binance USD-M mark-price klines as replay input:

```bash
python -m src.data.fetch_mark_klines --symbol BTCUSDT --timeframes 4h --start 2019-09-01
```

## Mark Price Replay

Frozen mark-replay config:

- [configs/frozen/btc_baseline_mark_replay.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/frozen/btc_baseline_mark_replay.yaml>)

Design:

- Signals remain on last-price bars.
- Entry/exit fills remain on configured fill source (`last` in current baseline mark replay).
- Stop trigger checks use mark-price high/low.
- Liquidation-safety diagnostics use mark-price high/low when available.

## Last vs Mark Alignment

Run:

```bash
python -m src.reports.mark_price_alignment --symbol BTCUSDT --timeframe 4h
```

Artifacts:

- `mark_price_alignment.csv`
- `mark_price_alignment_summary.json`
- `plots/close_spread.png`
- `plots/high_low_spread.png`

## Stop Execution Stress

Run:

```bash
python -m src.research.validation --config configs/validation/btc_stop_execution_stress.yaml
```

This matrix keeps alpha unchanged and stresses conservative stop fills via `execution.stop_extra_slippage_bps`.

## Candidate Decision Report

Run:

```bash
python -m src.reports.candidate_decision \
  --baseline-run runs/<baseline_realistic_run> \
  --mark-run runs/<mark_replay_run> \
  --execution-stress runs/<execution_stress_run>/execution_stress_summary.csv \
  --slippage-breakeven runs/<slippage_breakeven_run>/slippage_breakeven.csv
```

Outputs:

- `candidate_decision.json`
- `candidate_decision_summary.md`
- `candidate_decision_strict.json` and `candidate_decision_strict.md` when strict mark coverage is required

## HyroTrader 5k Two-Step Challenge Simulation (Bybit)

Run challenge-oriented backtests (research-only):

```bash
python -m src.challenge.run_hyro_backtest --config configs/hyrotrader/btc_bybit_hyro_5k_conservative.yaml
python -m src.challenge.run_hyro_backtest --config configs/hyrotrader/btc_bybit_hyro_5k_balanced.yaml
python -m src.challenge.run_hyro_backtest --config configs/hyrotrader/btc_bybit_hyro_5k_aggressive.yaml
```

Run candidate decision report:

```bash
python -m src.reports.hyro_candidate_decision --run runs/hyrotrader/<run_dir>
```

Key Hyro rules modeled:

- daily drawdown: `standard_trailing` (default) and `swing_fixed`
- max loss: 10%
- mandatory stop-loss obligation
- per-position 3% risk cap
- profit distribution rule (40% max counted daily contribution)
- minimum trading days qualification
- rolling challenge windows

Artifacts are saved under:

- `runs/hyrotrader/<timestamp>_<preset>/hyro_summary.json`
- `phase_results.csv`
- `rolling_windows.csv`
- `rule_breaches.csv`
- `daily_dd.csv`
- `profit_distribution.csv`
- `valid_trading_days.csv`
- `plots/`

Challenge assumptions are configurable in YAML and intentionally separated from alpha logic.

### HyroTrader Rules Modeled

- Phase 1 target: +500 USDT with minimum trading-days gate
- Phase 2 target: +250 USDT with minimum trading-days gate
- Configurable `strict_10_days_each_phase` and `phase_balance_mode`

### Daily Trailing Drawdown

- Default mode: `standard_trailing`
- Intraday reference is current-day peak equity
- Breach when peak-to-current drawdown exceeds 5% of initial balance

### Swing/Fixed Daily Drawdown

- Optional mode: `swing_fixed`
- Reference is start-of-day equity
- Breach when start-day to current drawdown exceeds daily limit

### Profit Distribution Rule

- Counted positive profit per UTC day is capped at 40% of phase target
- Excess daily profit still affects equity but does not count toward phase target

### Minimum Trading Days

- Valid day requires closed trade(s)
- Notional threshold and absolute PnL% threshold are configurable
- Counting mode defaults to `exit_day`

### Mandatory Stop-Loss Rule

- Entries without initial stop are invalid under Hyro challenge mode
- Invalid stop geometry is treated as rule breach

### Per-Position 3% Risk Cap

- Risk per position is evaluated from entry price, initial stop and quantity
- Breach threshold defaults to 150 USDT for 5k account

### Bybit Fees And Funding

- Taker fee baseline: 5.5 bps
- Maker fee reference: 2.0 bps
- Funding is included and stressable via `execution.funding_multiplier`

### Rolling Challenge Windows

- Default simulation mode: `rolling_windows`
- Window and step months are configurable to avoid single-start-date bias

### Hyro Candidate Decision

- `python -m src.reports.hyro_candidate_decision --run runs/hyrotrader/<run_dir>`
- Statuses: `research_only`, `challenge_candidate_with_caution`, `challenge_candidate`, `rejected_for_challenge`

## HyroTrader Phase 10 Challenge Optimization

Phase 9 baseline result was `full_two_step_pass_rate = 0%` across conservative/balanced/aggressive presets, with `target_not_reached` as the dominant failure reason.

Why this matters:

- `target_not_reached` dominance means the strategy is likely too slow for the challenge format.
- Firm rule limit `3%` risk per position is a maximum cap, not a recommended operating risk.
- Moving to lower timeframe can improve pass-rate potential, but cost/slippage sensitivity usually increases.

Run challenge pass-rate sweep (challenge metrics, not plain backtest metrics):

```bash
python -m src.challenge.hyro_sweep --config configs/validation/hyro_btc_bybit_challenge_sweep.yaml
```

Run challenge execution stress (pass-rate under worse fills):

```bash
python -m src.challenge.hyro_sweep --config configs/validation/hyro_btc_bybit_challenge_execution_stress.yaml
```

Rank sweep results by expected utility and conservative score:

```bash
python -m src.challenge.hyro_ranking --sweep runs/hyrotrader_sweeps/<run>/sweep_results.csv
```

Window-length realism report:

```bash
python -m src.reports.hyro_window_length_report --sweep runs/hyrotrader_sweeps/<run>/sweep_results.csv
```

Rule-breach root-cause analysis:

```bash
python -m src.reports.hyro_breach_analysis --run runs/hyrotrader_sweeps/<run>
```

Phase-aware preset (same alpha logic, risk scheduling only):

- [configs/hyrotrader/btc_bybit_hyro_5k_phase_aware.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/hyrotrader/btc_bybit_hyro_5k_phase_aware.yaml>)

Timeframe candidates with unchanged Donchian+ATR family:

- [configs/hyrotrader/btc_bybit_hyro_5k_1h.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/hyrotrader/btc_bybit_hyro_5k_1h.yaml>)
- [configs/hyrotrader/btc_bybit_hyro_5k_2h.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/hyrotrader/btc_bybit_hyro_5k_2h.yaml>)
- [configs/hyrotrader/btc_bybit_hyro_5k_4h.yaml](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/configs/hyrotrader/btc_bybit_hyro_5k_4h.yaml>)

Decision rule before buying challenge:

- Require non-trivial full two-step pass-rate under `standard_trailing` daily DD, realistic Bybit fees, realistic slippage, mandatory stop-loss, profit-distribution cap, and minimum trading-day rules.
- Require positive robustness at `slippage_bps >= 10`.
- If full pass-rate stays near zero, treat strategy as not suitable for this challenge format.

Important warnings:

- This is not live trading.
- This does not guarantee passing HyroTrader.
- Rules can change; verify against the HyroTrader dashboard before purchasing a challenge.
- Default daily drawdown mode is `standard_trailing` and is stricter than `swing_fixed`.
- The strategy must remain robust under Bybit taker fee `5.5 bps` plus realistic slippage assumptions.
- Do not treat this strategy as challenge-pass capable unless rolling simulation confirms pass-rate under realistic costs, trailing DD, profit-distribution caps, mandatory stops and minimum trading-day rules.
- Do not buy a HyroTrader challenge unless the simulator shows non-trivial full two-step pass-rate under the full rule set above.

## Strict Mark Coverage Validation

Phase 6 mark replay improved performance, but the full-sample replay used fallback bars where mark candles were missing.
Fallback bars must be audited before paper status decisions.

Strict mark replay requirement:

- run mark coverage audit
- identify strict coverage start
- rerun mark replay with zero fallback bars
- compare strict mark replay vs last replay on the same strict period

Paper candidate status from a non-strict mark replay should be treated as preliminary.

## Paper Execution Design

Design note: [docs/paper_execution_design.md](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/docs/paper_execution_design.md>)

## Mark Price Limitation And Next Step

Backtest uses OHLC candles and simplified execution assumptions. For Binance Futures, stop behavior and liquidation engines are mark-price-aware and venue-specific. Mark replay is required before any serious paper/live decision.

Design note: [docs/mark_price_replay_todo.md](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/docs/mark_price_replay_todo.md>)

## Current Decision Status (2026-05)

**Superseded by the [Research Results Summary](#research-results-summary-as-of-2026-05) section at the top of this README.** Earlier framing of "primary candidate / defensive combo / mark-replay pending" no longer reflects the project state.

Current honest position:

- **Project's best strategy** is BTC+ETH risk-reduced Donchian-4h (sizing 0.20 each, risk 1.5%, mandatory stop, 10 bps slippage). It is the only strategy that has demonstrably cleared a prop-firm 2-phase challenge mechanics on OOS backtest.
- **Two pre-registered prop-firm gate tests** (HyroTrader trailing-DD and CFT 2-Phase static-DD) both FAILED on 1 of 6 conditions each. HT missed the +10% return target by 0.5pp. CFT cleared challenge mechanics but missed a self-imposed PF quality gate (1.28 vs 1.6).
- **Outcome is legitimately ambiguous, not closed.** Per pre-registration discipline, no further research-iteration is allowed (no parameter sweeps, no gate adjustments). Deploy-decision is decoupled to a separate business plane.
- **Full-history caveat (critical):** the strategy has a max drawdown of −12.81% in 2023-06 and a longest underwater stretch of ~778 days. If we'd been live since 2020, either prop-firm rule set would have BREACHED in 2023. OOS 2025+2026 was a favorable window; do not assume the next window will be similar.
- **Improvement attempts all closed:** mean-reversion (Bollinger) failed structurally, alt-coin universe extension (XRP/DOGE/BNB) failed for 4 of 6 tested alts, daily timeframe variant gave comparable not better numbers. OHLCV+TA research queue is saturated for this universe.

This framework is still research/paper-preparation only. It does not implement live trading. Passing simulated backtests does not prove live profitability.

**Next legitimate step before any prop-firm-challenge purchase: 1-2 months of paper trading on live Bybit data, not another backtest variant.**

## Main Files

- [src/backtest/engine.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/backtest/engine.py>)
- [src/backtest/run_backtest.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/backtest/run_backtest.py>)
- [src/research/validation.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/research/validation.py>)
- [src/research/fixed_wfo_compare.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/research/fixed_wfo_compare.py>)
- [src/reports/trade_compare.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/trade_compare.py>)
- [src/reports/liquidation_safety.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/liquidation_safety.py>)
- [src/reports/mark_price_alignment.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/mark_price_alignment.py>)
- [src/reports/stop_trigger_diff.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/stop_trigger_diff.py>)
- [src/reports/mark_coverage_audit.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/mark_coverage_audit.py>)
- [src/reports/top_delta_trade_audit.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/top_delta_trade_audit.py>)
- [src/reports/candidate_decision.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/candidate_decision.py>)
- [src/data/fetch_bybit_klines.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/data/fetch_bybit_klines.py>)
- [src/data/fetch_bybit_mark_klines.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/data/fetch_bybit_mark_klines.py>)
- [src/data/fetch_bybit_funding.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/data/fetch_bybit_funding.py>)
- [src/data/bybit/fetch_bybit_klines.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/data/bybit/fetch_bybit_klines.py>)
- [src/data/bybit/fetch_bybit_mark_klines.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/data/bybit/fetch_bybit_mark_klines.py>)
- [src/data/bybit/fetch_bybit_funding.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/data/bybit/fetch_bybit_funding.py>)
- [src/reports/bybit_data_coverage.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/bybit_data_coverage.py>)
- [src/challenge/run_hyro_backtest.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/challenge/run_hyro_backtest.py>)
- [src/challenge/hyro_simulator.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/challenge/hyro_simulator.py>)
- [src/reports/hyro_candidate_decision.py](<e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH/src/reports/hyro_candidate_decision.py>)
