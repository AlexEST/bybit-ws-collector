from __future__ import annotations

import pandas as pd

from src.reports.trade_compare import match_trades


def make_trade(trade_id: int, entry_time: str, *, side: str = "long", net_pnl: float = 1.0) -> dict[str, object]:
    timestamp = pd.Timestamp(entry_time, tz="UTC")
    return {
        "trade_id": trade_id,
        "symbol": "BTCUSDT",
        "side": side,
        "entry_time": timestamp,
        "exit_time": timestamp + pd.Timedelta(hours=8),
        "entry_price": 100.0,
        "exit_price": 101.0,
        "net_pnl": net_pnl,
        "return_pct": net_pnl / 100.0,
        "bars_held": 2,
        "exit_reason": "atr_stop",
    }


def test_match_trades_exact_entry_time() -> None:
    baseline = pd.DataFrame([make_trade(1, "2024-01-01 00:00:00")])
    defensive = pd.DataFrame([make_trade(10, "2024-01-01 00:00:00", net_pnl=2.0)])

    comparison, summary = match_trades(
        baseline_trades=baseline,
        defensive_trades=defensive,
        entry_tolerance=pd.Timedelta(hours=4),
    )

    assert len(comparison) == 1
    assert int(comparison.iloc[0]["baseline_trade_id"]) == 1
    assert int(comparison.iloc[0]["defensive_trade_id"]) == 10
    assert summary["matched_trades"] == 1


def test_match_trades_with_entry_tolerance() -> None:
    baseline = pd.DataFrame([make_trade(1, "2024-01-01 00:00:00", side="short", net_pnl=-0.1)])
    defensive = pd.DataFrame([make_trade(10, "2024-01-01 04:00:00", side="short", net_pnl=-0.5)])

    comparison, summary = match_trades(
        baseline_trades=baseline,
        defensive_trades=defensive,
        entry_tolerance=pd.Timedelta(hours=4),
    )

    assert len(comparison) == 1
    assert summary["matched_trades"] == 1
    assert comparison.iloc[0]["classification"] == "worsened"


def test_unmatched_trades_flow_into_summary() -> None:
    baseline = pd.DataFrame(
        [
            make_trade(1, "2024-01-01 00:00:00", net_pnl=-2.0),
            make_trade(2, "2024-01-02 00:00:00", net_pnl=3.0),
        ]
    )
    defensive = pd.DataFrame([make_trade(10, "2024-01-01 00:00:00", net_pnl=0.0)])

    _, summary = match_trades(
        baseline_trades=baseline,
        defensive_trades=defensive,
        entry_tolerance=pd.Timedelta(hours=1),
    )

    assert summary["matched_trades"] == 1
    assert summary["unmatched_baseline_trades"] == 1
    assert summary["unmatched_defensive_trades"] == 0
    assert summary["breakeven_saved_count"] == 1
