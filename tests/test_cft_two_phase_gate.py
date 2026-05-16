from __future__ import annotations

import pandas as pd

from src.research.cft_two_phase_gate import (
    INITIAL_BALANCE,
    DAILY_DD_LIMIT_USDT,
    MAX_DD_FLOOR_USDT,
    PHASE1_TARGET_USDT,
    PHASE2_TARGET_USDT,
    simulate_active_enforcement,
)


def _equity_frame(timestamps: list[pd.Timestamp], equities: list[float]) -> pd.DataFrame:
    return pd.DataFrame({"timestamp": timestamps, "combined_equity": equities})


def test_phase1_completes_when_equity_hits_5400() -> None:
    ts = pd.date_range("2025-01-01 00:00:00+00:00", periods=12, freq="4h")
    eqs = [5000.0, 5050.0, 5120.0, 5200.0, 5280.0, 5340.0, 5380.0, 5400.0, 5420.0, 5410.0, 5430.0, 5500.0]
    sim = simulate_active_enforcement(_equity_frame(ts, eqs))
    assert sim.phase1_completed is True
    assert sim.phase1_completion_equity is not None
    assert sim.phase1_completion_equity >= PHASE1_TARGET_USDT


def test_phase2_target_reached_when_continued_path_climbs_to_5250() -> None:
    ts = pd.date_range("2025-01-01 00:00:00+00:00", periods=20, freq="4h")
    eqs = [5000.0, 5100.0, 5200.0, 5300.0, 5400.0, 5450.0, 5500.0, 5550.0, 5600.0, 5650.0,
           5700.0, 5750.0, 5800.0, 5850.0, 5900.0, 5950.0, 6000.0, 6050.0, 6100.0, 6150.0]
    sim = simulate_active_enforcement(_equity_frame(ts, eqs))
    assert sim.phase1_completed is True
    assert sim.phase2_completed is True


def test_max_dd_breach_halts_simulation() -> None:
    ts = pd.date_range("2025-01-01 00:00:00+00:00", periods=10, freq="4h")
    eqs = [5000.0, 4900.0, 4800.0, 4700.0, 4600.0, 4500.0, 4499.0, 4400.0, 4300.0, 4200.0]
    sim = simulate_active_enforcement(_equity_frame(ts, eqs))
    assert sim.halt_reason == "max_dd_breach"
    assert sim.phase1_max_dd_breach_ts is not None
    assert sim.phase1_completed is False


def test_daily_dd_breach_locks_equity_for_rest_of_day() -> None:
    ts = pd.date_range("2025-01-01 00:00:00+00:00", periods=12, freq="4h")
    eqs = [5000.0, 4950.0, 4900.0, 4800.0, 4720.0, 4710.0, 5100.0, 5150.0, 5200.0, 5250.0, 5300.0, 5350.0]
    sim = simulate_active_enforcement(_equity_frame(ts, eqs))
    assert len(sim.phase1_daily_dd_breaches) == 1
    breach = sim.phase1_daily_dd_breaches[0]
    assert breach["daily_dd_usdt"] > DAILY_DD_LIMIT_USDT
    locked_eq = breach["breach_equity"]
    same_day_after = sim.enforced_equity[
        (sim.enforced_equity["timestamp"] > breach["timestamp"]) &
        (sim.enforced_equity["timestamp"].dt.floor("D") == pd.Timestamp(breach["timestamp"]).floor("D"))
    ]
    assert all(same_day_after["enforced_equity"] == locked_eq)


def test_clean_path_with_no_breach_matches_combined_equity() -> None:
    ts = pd.date_range("2025-01-01 00:00:00+00:00", periods=15, freq="4h")
    eqs = [5000.0, 5010.0, 5020.0, 5005.0, 5015.0, 5030.0, 5050.0, 5040.0, 5060.0, 5080.0, 5100.0, 5120.0, 5150.0, 5180.0, 5200.0]
    sim = simulate_active_enforcement(_equity_frame(ts, eqs))
    assert sim.phase1_max_dd_breach_ts is None
    assert sim.phase1_completed is False
    enforced_vals = sim.enforced_equity["enforced_equity"].tolist()
    assert enforced_vals == eqs


def test_constants_reflect_cft_rules() -> None:
    assert INITIAL_BALANCE == 5000.0
    assert MAX_DD_FLOOR_USDT == 4500.0
    assert DAILY_DD_LIMIT_USDT == 250.0
    assert PHASE1_TARGET_USDT == 5400.0
    assert PHASE2_TARGET_USDT == 5250.0
