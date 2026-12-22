# CLAUDE.md

Guidance for Claude Code working in this repo. Keep edits aligned with the rules below; full user-facing docs live in [README.md](README.md).

## Project

Transparent Python research framework for BTCUSDT trend-following backtests on **Binance USD-M Futures** and **Bybit linear futures** using only **public** market-data endpoints. Research / paper-preparation only — no live trading, no API keys, no order routing.

- Symbol: `BTCUSDT`
- Strategy family: Donchian breakout + ATR trailing stop, daily MA200 regime filter
- Research period: `2019-09-01` → latest
- Python deps: see [requirements.txt](requirements.txt) (pandas, numpy, requests, ccxt, pyyaml, matplotlib, pytest)

## Repo Layout

- [src/backtest/](src/backtest/) — `engine.py`, `execution.py`, `risk.py`, `portfolio.py`, `metrics.py`, `warmup.py`, `run_backtest.py`
- [src/strategies/donchian_trend.py](src/strategies/donchian_trend.py) — only strategy in scope
- [src/features/indicators.py](src/features/indicators.py) — Donchian, ATR, regime MA
- [src/data/](src/data/) — Binance + Bybit public fetchers (klines, mark klines, funding); `bybit/` subpackage mirrors top-level Bybit fetchers
- [src/research/](src/research/) — `validation.py`, `sweep.py`, `walk_forward.py`, `fixed_wfo_compare.py`, `cost_aware_ranking.py`
- [src/reports/](src/reports/) — post-run analytics (trade compare, liquidation safety, mark coverage audit, candidate decision, etc.)
- [src/challenge/](src/challenge/) — HyroTrader 5k two-step challenge simulator (research-only)
- [src/research_intraday/](src/research_intraday/) — intraday research scaffolding
- [configs/](configs/) — YAML configs grouped by purpose: root (baseline/defensive), `frozen/` (immutable snapshots), `sweeps/`, `validation/`, `walk_forward/`, `hyrotrader/`, `intraday/`, `challenges/`
- [tests/](tests/) — pytest suite, run with `pytest`
- `data/raw/...` — fetched CSV/JSON (gitignored content); `runs/...` — timestamped run artifacts

## Module Invocation Convention

Always run as a module from the repo root, not as a script:

```powershell
python -m src.backtest.run_backtest --config configs/btc_donchian_4h.yaml
python -m src.research.validation --config configs/validation/btc_robustness.yaml
python -m src.challenge.run_hyro_backtest --config configs/hyrotrader/btc_bybit_hyro_5k_balanced.yaml
pytest
```

Imports are absolute from `src.` (e.g. `from src.backtest.engine import ...`). Preserve this when adding files.

## Critical Invariants

These are correctness-load-bearing. Do not break them when editing.

### No-Lookahead

- Donchian uses `rolling(...).max().shift(1)` / `.min().shift(1)`.
- ATR trailing stop uses `atr_lagged`, never current-bar ATR.
- Higher-timeframe regime is built from already-closed bars and joined via backward `merge_asof`.
- Exit logic runs **before** new entries within the same bar.
- `execution.funding_multiplier` only scales funding cash flow — it must not influence signals or regime.

[tests/test_no_lookahead.py](tests/test_no_lookahead.py) guards this; run it after touching strategy / feature code.

### Indicator Warm-up

- A run whose `start` is later than its data must get history back to `start - indicator_warmup(...)` ([src/backtest/warmup.py](src/backtest/warmup.py)). Never cut bars at `start` before the indicators see them: MA200 then uses up about 200 days of the window.
- Metrics cover only the traded window and are measured from initial equity.
- Stitched OOS curves must not overlap; `stitch_oos_results` raises an error if they do.

[tests/test_indicator_warmup.py](tests/test_indicator_warmup.py) guards this.

### Frozen Configs Are Immutable

Configs under [configs/frozen/](configs/frozen/) are anti-overfit snapshots used as holdout baselines. **Do not edit their parameters.** If you need a variant, add a new file.

### Modeling Assumptions (don't silently change)

- Single symbol, single open position
- `position_size = equity * position_size_fraction * leverage / fill_price`
- Funding applied at `funding_time` while a position is open; precise for `4h`/`8h`, ambiguous for `12h`/`1d`
- Mark-replay uses mark-price high/low for stop trigger and liquidation-safety only; alpha logic stays on last-price bars
- Liquidation modelling is an approximation, not a Binance-engine replica

## Run Artifacts

Each backtest run writes a timestamped directory under `runs/` containing: `metrics.json`, `trades.csv`, `equity_curve.csv`, `signals.csv`, `funding_ledger.csv`, `trade_attribution.csv`, `attribution_summary.json`, `liquidation_safety.csv`, `liquidation_safety_summary.json`, `summary.md`. Reports/validations write their own CSV/JSON/MD plus `plots/` where applicable. Don't rename these — downstream reports key off the filenames.

## Decision Status (current)

No strategy has an established edge (audit of 2026-12-22, [docs/audit_2026_12_report.md](docs/audit_2026_12_report.md)). Donchian-4h on BTC+ETH has a pooled Sharpe of 0.46 with a 95% interval from -0.29 to 1.16. Both prop-firm gates fail.

- Do not quote 4h Donchian results from before the audit: a regime lookahead inflated them.
- All data up to 2026-12-21 is used. Do not tune on it; a new idea needs later data or a different source.
- BTC+ETH was chosen after seeing 2025-2026, so that window is not out-of-sample for it.

Defensive combo is experimental and was tuned after observing 2022, so its 2022 improvement is not independent evidence. It shows no clear advantage over the baseline in the fixed WFO comparison. Mark-replay results are preliminary until a strict zero-fallback rerun is reviewed. Required evidence before any paper/live step:

1. positive performance at fee 5 bps + slippage 5 bps
2. acceptable performance at slippage ≥ 10 bps
3. strict mark-price replay with zero fallback bars
4. paper trading with real order simulation

When making code changes that could influence reported edge (costs, stops, funding, fills), call out the implication explicitly — this project is conservative about claiming edge.

## HyroTrader Challenge Module

[src/challenge/](src/challenge/) simulates the HyroTrader 5k two-step challenge for research only. Challenge rules (daily DD modes `standard_trailing` / `swing_fixed`, 10% max loss, mandatory stop-loss, 3% per-position risk cap, 40% profit-distribution cap, minimum trading days, rolling windows) live in YAML and are intentionally separated from alpha logic. Do not entangle challenge rules with strategy code.

## Style

- Type-annotated dataclasses for configs (`@dataclass(frozen=True)` is the norm — see [src/backtest/engine.py](src/backtest/engine.py)).
- pandas-first; avoid per-row Python loops in hot paths unless the bar-by-bar engine requires it.
- Tests are the source of truth for expected behavior — when fixing a bug, add or update a test in [tests/](tests/).
- No emojis in code or docs.
