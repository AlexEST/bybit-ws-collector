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

## Research Results (as of 2026-12)

**No strategy tested here has an established edge.** The main candidate, Donchian-4h on BTC+ETH, has a Sharpe of
0.46 on all data pooled, with a 95% interval from -0.29 to 1.16.

> Results published before 2026-12-22 are withdrawn. A lookahead bug in the daily regime filter inflated every 4h
> Donchian number, and late-start runs lost months to indicator warm-up. What changed and why:
> [docs/audit_2026_12_report.md](docs/audit_2026_12_report.md).

Costs are 5 bps fee + 10 bps slippage per side unless noted. Data ends in May 2026, except in the holdout test.

### Donchian-4h by asset, full position size

| Asset | Data from | Return | Profit factor | Max drawdown | Return 2025-26 | Profit factor 2025-26 |
|---|---|---:|---:|---:|---:|---:|
| BTC | 2020-03 | +53.0% | 1.15 | -37% | +8.4% | 1.20 |
| ETH | 2021-03 | +3.7% | 1.02 | -54% | +45.6% | 1.52 |
| SOL | 2021-11 | +60.6% | 1.13 | -42% | +17.5% | 1.17 |
| XRP | 2021-05 | +27.6% | 1.09 | -76% | +20.1% | 1.27 |
| DOGE | 2021-06 | -47.3% | 0.82 | -72% | -11.3% | 0.90 |
| BNB | 2021-06 | -34.9% | 0.86 | -50% | -22.9% | 0.71 |

- BTC and ETH do not stand out. They were picked by their 2025-26 result, where SOL and XRP also beat BTC.
- Profit is concentrated: without its five best trades BTC loses 36%.
- Walk-forward on BTC, 2022-2025: +30.4%, Sharpe 0.38, max drawdown -46%, at lower costs of 4 + 2 bps.

### Holdout test

The rules were committed before the data was downloaded: [docs/audit_2026_12_prereg.md](docs/audit_2026_12_prereg.md).

- The BTC+ETH edge is "not established", because the interval above includes zero.
- None of three alternatives was accepted as an improvement: the same rule on six assets, a slower Donchian
  ensemble, and a time-series momentum ensemble.
- All data up to 2026-12-21 is now used. A new idea needs later data or a different source.

### BTC+ETH at reduced size

Donchian-4h on both assets, `position_size_fraction=0.20` each, 1.5% risk cap per trade, mandatory stop,
2020-04 to 2026-05. ETH joins in 2021-03.

| Metric | Value |
|---|---:|
| Total return | +24.0% |
| CAGR | 3.6% |
| Sharpe | 0.42 |
| Max drawdown | -13.2% (2023-11-08) |
| Longest time below a previous peak | 877 days |
| Trades | 293 |
| Profit factor | 1.21 |

| 2020 (from April) | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to May) |
|---:|---:|---:|---:|---:|---:|---:|
| +4.7% | -5.8% | +2.9% | +0.8% | +8.1% | +6.4% | +5.6% |

An account opened at the June 2022 peak would have lost 13% by November 2023, past the 10% loss limit of both prop
firms below.

### Prop-firm challenge gates

Same strategy and size, 2025-01 to 2026-05, 5,000 USDT account. **Both gates FAIL**, each on profit factor.

| | HyroTrader | CFT 2-Phase |
|---|---|---|
| Drawdown rule breaches | 0 | 0 |
| Profit target | reached, +13.4% (needs +10%) | both phases reached, 2025-10-05 and 2026-02-04 |
| Profit factor (needs 1.6) | **1.58** | **1.31** |
| Trades | 68 | 68 |

Reaching the targets is weak evidence, because BTC+ETH was chosen after seeing this same window.

### Other strategies tested

| Strategy | Market and period | Result | Verdict |
|---|---|---|---|
| Donchian-1d, reduced size | BTC+ETH, 2020-2026 | CAGR 3.5%, Sharpe 0.52, max drawdown -10.7%, 788 days below a peak | no clear difference from 4h |
| Funding-percentile filter | BTC 4h, 2025-26 | filter +4.5% to +7.0%, reversed filter +12%, no filter +8.4% | failed: the reverse does better |
| Bollinger reversion (20, 2) | BTC and ETH 4h, 2020-2026 | profit factor 0.71 and 0.96 | loses money |
| Asian session breakout | BTC intraday, 2024 | -3.87%, profit factor 0.91 | loses money |
| EMA pullback trend | BTC intraday, 2024 | -5.85%, profit factor 0.78 | loses money |
| VWAP mean reversion | BTC intraday, 2024 | -8.40%, profit factor 0.19 | loses money |
| Opening range breakout + sniper + ATR filter | BTC intraday, 2024 | -0.66%, profit factor 0.98 | no edge |
| CVD divergence base rate | live Bybit trades, 3 days, 38 swings | lift -21% against random | no edge |

The first three rows were re-run in 2026-12. The intraday and CVD rows were not; they do not use the code that was
fixed. Intraday runs used 5.5 bps fee + 5 bps slippage.

### Next steps

1. Do not buy a prop-firm challenge on this evidence.
2. Paper trade the BTC+ETH baseline and the slower six-asset ensemble side by side, with rules fixed in advance.
   This measures real slippage, not edge: confirming a Sharpe of 0.46 takes about 18 years of data.
3. Untested ideas: BTC/ETH pair trading, order flow, cross-exchange basis, on-chain flows.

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
- a run that starts later than its data warms its indicators on the earlier bars and trades from the first bar of its window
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

Phase 9 baseline result was `full_two_step_pass_rate = 0%` across conservative/balanced/aggressive presets, with `target_not_reached` as the dominant failure reason. A re-run on the fixed code in 2026-12 gives the same result.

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

## Current Decision Status (2026-12)

No strategy is cleared for a prop-firm challenge or live trading. See
[Research Results](#research-results-as-of-2026-12) for the evidence and next steps.

This framework is research and paper preparation only. It does not implement live trading. Passing simulated backtests
does not prove live profitability.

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
