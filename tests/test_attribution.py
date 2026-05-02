from __future__ import annotations

import pandas as pd

from src.reports.attribution import build_attribution_summary, build_trade_attribution, summarize_group


def _sample_trades() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "trade_id": [1, 2],
            "side": ["long", "short"],
            "entry_time": pd.to_datetime(["2024-01-01 00:00:00+00:00", "2024-02-01 00:00:00+00:00"]),
            "exit_time": pd.to_datetime(["2024-01-02 00:00:00+00:00", "2024-02-03 00:00:00+00:00"]),
            "entry_price": [100.0, 110.0],
            "exit_price": [105.0, 100.0],
            "quantity": [1.0, 1.0],
            "gross_pnl": [5.0, 10.0],
            "net_pnl": [4.0, 9.0],
            "fees": [1.0, 1.0],
            "funding_pnl": [0.0, 0.0],
            "return_pct": [0.05, 0.0909090909],
            "bars_held": [6, 12],
            "exit_reason": ["atr_stop", "end_of_test"],
            "entry_notional": [100.0, 110.0],
            "entry_atr_pct": [0.01, 0.03],
            "entry_regime_state": [1, -1],
            "mfe_pct": [0.08, 0.12],
            "mae_pct": [-0.02, -0.01],
            "funding_events": [0, 1],
            "entry_scale_factor": [1.0, 0.5],
        }
    )


def test_build_trade_attribution_adds_buckets() -> None:
    attribution = build_trade_attribution(_sample_trades())

    assert "duration_bucket" in attribution.columns
    assert "entry_month" in attribution.columns
    assert "entry_regime_label" in attribution.columns


def test_summarize_group_returns_side_level_stats() -> None:
    attribution = build_trade_attribution(_sample_trades())
    summary = summarize_group(attribution, "side")

    assert set(summary["side"]) == {"long", "short"}
    assert summary["trades"].sum() == 2


def test_build_attribution_summary_returns_core_totals() -> None:
    attribution = build_trade_attribution(_sample_trades())
    summary = build_attribution_summary(attribution)

    assert summary["trades"] == 2
    assert summary["total_net_pnl"] == 13.0
