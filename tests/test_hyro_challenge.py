from __future__ import annotations

import pandas as pd

from src.challenge.hyro import HyroChallengeRules, evaluate_hyro_two_step


def _build_rules() -> HyroChallengeRules:
    return HyroChallengeRules.from_dict(
        {
            "challenge": {
                "name": "hyrotrader_5k_two_step",
                "initial_balance": 5000.0,
                "currency": "USDT",
                "platform": "bybit",
                "model": "two_step",
                "trailing_daily_drawdown": True,
                "max_risk_per_trade_pct": 0.03,
                "profit_distribution_max_share": 0.40,
                "min_trade_notional_pct_for_day": 0.05,
                "min_trade_pnl_pct_for_day": 0.01,
                "phases": [
                    {
                        "name": "phase_1",
                        "profit_target_pct": 0.10,
                        "min_trading_days": 10,
                        "daily_drawdown_pct": 0.05,
                        "max_loss_pct": 0.10,
                    },
                    {
                        "name": "phase_2",
                        "profit_target_pct": 0.05,
                        "min_trading_days": 5,
                        "daily_drawdown_pct": 0.05,
                        "max_loss_pct": 0.10,
                    },
                ],
            }
        }
    )


def _equity_curve_with_constant_growth(days: int, growth: float) -> pd.DataFrame:
    timestamps = pd.date_range("2024-01-01", periods=days, freq="1D", tz="UTC")
    equity = [100000.0]
    for _ in range(1, days):
        equity.append(equity[-1] * (1.0 + growth))
    return pd.DataFrame({"timestamp": timestamps, "equity": equity, "cash": equity, "exposure_notional": 0.0})


def _qualifying_trades(days: int, *, breach_risk_on_day: int | None = None) -> pd.DataFrame:
    rows = []
    base = pd.Timestamp("2024-01-01 00:00:00+00:00")
    for day in range(1, days + 1):
        stop_price = 98.0
        if breach_risk_on_day is not None and day == breach_risk_on_day:
            stop_price = 30.0
        rows.append(
            {
                "trade_id": day,
                "entry_time": base + pd.Timedelta(days=day - 1, hours=1),
                "exit_time": base + pd.Timedelta(days=day),
                "side": "long",
                "entry_price": 100.0,
                "exit_price": 102.0,
                "quantity": 5.0,
                "net_pnl": 20.0,
                "fees": 1.0,
                "entry_notional": 500.0,
                "entry_stop_initial": stop_price,
            }
        )
    return pd.DataFrame(rows)


def test_hyro_two_step_passes_on_consistent_growth() -> None:
    rules = _build_rules()
    equity_curve = _equity_curve_with_constant_growth(days=25, growth=0.01)
    trades = _qualifying_trades(days=20)

    phases, summary, trade_risk = evaluate_hyro_two_step(
        equity_curve=equity_curve,
        trades=trades,
        rules=rules,
    )

    assert summary["challenge_passed"] is True
    assert len(phases) == 2
    assert phases["passed"].all()
    assert trade_risk["risk_breached"].sum() == 0


def test_hyro_two_step_fails_on_risk_breach() -> None:
    rules = _build_rules()
    equity_curve = _equity_curve_with_constant_growth(days=25, growth=0.01)
    trades = _qualifying_trades(days=20, breach_risk_on_day=3)

    phases, summary, trade_risk = evaluate_hyro_two_step(
        equity_curve=equity_curve,
        trades=trades,
        rules=rules,
    )

    assert summary["challenge_passed"] is False
    assert summary["failed_phase"] == "phase_1"
    assert "risk" in str(summary["fail_reason"])
    assert trade_risk["risk_breached"].sum() >= 1
    assert bool(phases.iloc[0]["failed"]) is True
