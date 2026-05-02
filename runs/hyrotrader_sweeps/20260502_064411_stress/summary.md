# Hyro Challenge Sweep

- Combos executed: `2`
- Any combo with full pass rate > 0: `True`
- Any combo with full pass rate >= 10%: `False`
- Any combo with rule_breach_rate <= 10%: `True`
- Best full pass rate combo: `combo_0001` with `5.00%`
- Best risk_per_trade_pct by full pass-rate: `0.75`

Window length effect (mean full pass-rate):

Interpretation:
- If full pass-rate remains near zero across configs, BTC-only trend logic is too slow for this challenge format.
- If only long windows (18m/24m) improve pass-rate, practical challenge feasibility is weak.

Artifacts: `runs\hyrotrader_sweeps\20260502_064411_stress`
