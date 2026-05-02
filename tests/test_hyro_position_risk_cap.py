from __future__ import annotations

from src.challenge.hyro_simulator import evaluate_challenge_window
from tests.helpers_hyro import make_equity_curve, make_rules, make_trades


def test_position_risk_above_150usdt_breaches_rule() -> None:
    rules = make_rules()
    equity = make_equity_curve([5000, 5020, 5040, 5060], freq="1H")
    trades = make_trades(
        [
            {
                "trade_id": 1,
                "entry_time": "2024-01-01T00:00:00Z",
                "exit_time": "2024-01-01T02:00:00Z",
                "side": "long",
                "entry_price": 100.0,
                "entry_stop_initial": 50.0,
                "quantity": 4.0,
                "entry_notional": 400.0,
                "net_pnl": 20.0,
            }
        ]
    )
    _, breaches, _, _, _ = evaluate_challenge_window(equity_curve=equity, trades=trades, rules=rules)
    assert (breaches["rule"] == "max_risk_per_position_breach").any()
