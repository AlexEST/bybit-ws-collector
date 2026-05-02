from __future__ import annotations

from src.challenge.hyro_simulator import evaluate_challenge_window
from tests.helpers_hyro import make_equity_curve, make_rules, make_trades


def _phase_trades(total_days: int) -> list[dict]:
    rows = []
    for day in range(total_days):
        day_start = f"2024-01-{day + 1:02d}"
        day_end = f"2024-01-{day + 1:02d}"
        rows.append(
            {
                "trade_id": day + 1,
                "entry_time": f"{day_start}T00:00:00Z",
                "exit_time": f"{day_end}T12:00:00Z",
                "side": "long",
                "entry_price": 100.0,
                "entry_stop_initial": 90.0,
                "quantity": 3.0,
                "entry_notional": 300.0,
                "net_pnl": 50.0,
            }
        )
    return rows


def test_phase1_and_phase2_pass_when_targets_and_days_met() -> None:
    rules = make_rules()
    equity = make_equity_curve([5000 + i * 30 for i in range(25)], freq="1D")
    trades = make_trades(_phase_trades(15))

    phase_results, _, _, _, _ = evaluate_challenge_window(equity_curve=equity, trades=trades, rules=rules)

    p1 = phase_results[phase_results["phase"] == "phase1"].iloc[0]
    p2 = phase_results[phase_results["phase"] == "phase2"].iloc[0]
    assert bool(p1["phase_pass"]) is True
    assert bool(p2["phase_pass"]) is True
    assert int(p1["valid_trading_days"]) >= 10
    assert int(p2["valid_trading_days"]) >= 5


def test_phase2_fails_if_min_days_not_met() -> None:
    rules = make_rules()
    equity = make_equity_curve([5000 + i * 30 for i in range(20)], freq="1D")
    trades = make_trades(_phase_trades(12))

    phase_results, _, _, _, _ = evaluate_challenge_window(equity_curve=equity, trades=trades, rules=rules)

    p1 = phase_results[phase_results["phase"] == "phase1"].iloc[0]
    p2 = phase_results[phase_results["phase"] == "phase2"].iloc[0]
    assert bool(p1["phase_pass"]) is True
    assert bool(p2["phase_pass"]) is False
