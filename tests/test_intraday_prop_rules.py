from __future__ import annotations

import pandas as pd

from src.research_intraday.prop_rules import PropRuleState


def test_daily_drawdown_stop_triggers_at_4pct() -> None:
    state = PropRuleState(initial_equity=5000, daily_drawdown_stop_pct=4.0, total_drawdown_stop_pct=80.0)
    ts = pd.Timestamp("2024-01-01 00:00:00+00:00")
    state.update(ts, 5000)
    result = state.update(ts + pd.Timedelta(hours=1), 4790)  # 4.2% from peak
    assert result["daily_stop_now"] is True
    assert result["trading_enabled_today"] is False


def test_total_drawdown_stop_triggers_at_8pct() -> None:
    state = PropRuleState(initial_equity=5000, daily_drawdown_stop_pct=80.0, total_drawdown_stop_pct=8.0)
    ts = pd.Timestamp("2024-01-01 00:00:00+00:00")
    state.update(ts, 5000)
    result = state.update(ts + pd.Timedelta(hours=1), 4590)
    assert result["total_stop_now"] is True
    assert result["trading_enabled_total"] is False
