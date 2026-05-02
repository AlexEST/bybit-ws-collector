from __future__ import annotations

from src.challenge.hyro_simulator import evaluate_challenge_window
from tests.helpers_hyro import make_equity_curve, make_rules, make_trades


def test_trade_without_stop_triggers_mandatory_stop_breach() -> None:
    rules = make_rules()
    equity = make_equity_curve([5000, 5010, 5020, 5030], freq="1H")
    trades = make_trades(
        [
            {
                "trade_id": 1,
                "entry_time": "2024-01-01T00:00:00Z",
                "exit_time": "2024-01-01T02:00:00Z",
                "side": "long",
                "entry_price": 100.0,
                "entry_stop_initial": None,
                "quantity": 5.0,
                "entry_notional": 500.0,
                "net_pnl": 10.0,
            }
        ]
    )
    _, breaches, _, _, _ = evaluate_challenge_window(equity_curve=equity, trades=trades, rules=rules)
    assert (breaches["rule"] == "mandatory_stop_loss_breach").any()
