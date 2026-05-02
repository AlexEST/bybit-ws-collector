from __future__ import annotations

from src.challenge.hyro_simulator import evaluate_challenge_window
from tests.helpers_hyro import make_equity_curve, make_rules, make_trades


def test_standard_trailing_daily_dd_breach() -> None:
    rules = make_rules(rules={"daily_drawdown_mode": "standard_trailing"})
    equity = make_equity_curve([5000, 5200, 4900, 4950], freq="1H")
    trades = make_trades([])
    _, breaches, _, _, _ = evaluate_challenge_window(equity_curve=equity, trades=trades, rules=rules)
    assert (breaches["rule"] == "daily_drawdown_breach").any()


def test_swing_fixed_daily_dd_uses_start_of_day_equity() -> None:
    rules = make_rules(rules={"daily_drawdown_mode": "swing_fixed"})
    equity = make_equity_curve([5000, 5200, 4900, 4950], freq="1H")
    trades = make_trades([])
    _, breaches, _, _, _ = evaluate_challenge_window(equity_curve=equity, trades=trades, rules=rules)
    assert not (breaches["rule"] == "daily_drawdown_breach").any()
