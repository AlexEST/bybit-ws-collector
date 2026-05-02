# Hyro Challenge Sweep

- Combos executed: `120`
- Any combo with full pass rate > 0: `True`
- Any combo with full pass rate >= 10%: `True`
- Any combo with rule_breach_rate <= 10%: `True`
- Best full pass rate combo: `combo_0005` with `100.00%`
- Best risk_per_trade_pct by full pass-rate: `0.5`

Window length effect (mean full pass-rate):
- `24m`: `33.49%`
- `18m`: `12.50%`
- `12m`: `1.09%`
- `6m`: `0.00%`
- `9m`: `0.00%`

Interpretation:
- If full pass-rate remains near zero across configs, BTC-only trend logic is too slow for this challenge format.
- If only long windows (18m/24m) improve pass-rate, practical challenge feasibility is weak.

Artifacts: `runs\hyrotrader_sweeps\20260501_113438_challenge_sweep`
