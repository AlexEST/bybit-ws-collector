from __future__ import annotations

from src.challenge.hyro_simulator import evaluate_challenge_window
from tests.helpers_hyro import make_equity_curve, make_rules, make_trades


def test_max_loss_breach_at_4500_or_lower() -> None:
    rules = make_rules()
    equity = make_equity_curve([5000, 4700, 4499, 4600], freq="1H")
    trades = make_trades([])
    _, breaches, _, _, _ = evaluate_challenge_window(equity_curve=equity, trades=trades, rules=rules)
    assert (breaches["rule"] == "max_loss_breach").any()
