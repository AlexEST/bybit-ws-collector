from __future__ import annotations

import pandas as pd

from src.research_intraday.intraday_backtester import run_intraday_backtest


def _base_config(slippage_bps: float = 0.0) -> dict:
    return {
        "data": {"symbol": "BTCUSDT"},
        "portfolio": {"initial_equity": 5000.0, "risk_per_trade_pct": 1.0, "max_leverage": 2.0},
        "risk": {"risk_per_trade_pct": 1.0, "max_risk_per_trade_pct": 1.0, "max_simultaneous_trades": 2},
        "execution": {"taker_fee_pct": 0.055, "slippage_bps": slippage_bps, "stop_extra_slippage_bps": 5.0, "conservative_same_bar_sl_tp": True},
        "prop_rules": {"daily_drawdown_stop_pct": 50.0, "total_drawdown_stop_pct": 50.0, "max_simultaneous_open_trades": 2},
    }


def test_same_bar_sl_tp_uses_sl_first_and_fee_both_sides() -> None:
    bars = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                ["2024-01-01 00:00:00+00:00", "2024-01-01 00:05:00+00:00", "2024-01-01 00:10:00+00:00"],
                utc=True,
            ),
            "open": [100.0, 100.0, 100.0],
            "high": [100.0, 102.0, 100.0],
            "low": [100.0, 98.0, 100.0],
            "close": [100.0, 100.0, 100.0],
            "volume": [1.0, 1.0, 1.0],
        }
    )
    signals = pd.DataFrame(
        [
            {
                "signal_time": pd.Timestamp("2024-01-01 00:00:00+00:00"),
                "side": 1,
                "stop_price": 99.0,
                "take_profit_price": 101.0,
                "rr": 1.0,
                "strategy_name": "x",
                "session_tag": "s",
                "time_exit_utc": pd.NA,
                "tp_mode": "rr",
                "meta": {},
            }
        ]
    )
    trades, _, _, _ = run_intraday_backtest(bars=bars, signals=signals, config=_base_config())
    assert len(trades) == 1
    assert trades.iloc[0]["exit_reason"] == "stop_loss"
    assert trades.iloc[0]["fees"] > 0.0


def test_slippage_worsens_execution() -> None:
    bars = pd.DataFrame(
        {
            "timestamp": pd.date_range("2024-01-01 00:00:00+00:00", periods=4, freq="5min"),
            "open": [100.0, 100.0, 101.0, 101.0],
            "high": [100.0, 102.0, 102.0, 101.0],
            "low": [100.0, 99.0, 100.0, 101.0],
            "close": [100.0, 101.0, 101.0, 101.0],
            "volume": 1.0,
        }
    )
    signals = pd.DataFrame(
        [
            {
                "signal_time": pd.Timestamp("2024-01-01 00:00:00+00:00"),
                "side": 1,
                "stop_price": 99.0,
                "take_profit_price": 101.5,
                "rr": 1.5,
                "strategy_name": "x",
                "session_tag": "s",
                "time_exit_utc": pd.NA,
                "tp_mode": "rr",
                "meta": {},
            }
        ]
    )
    trades_lo, _, _, _ = run_intraday_backtest(bars=bars, signals=signals, config=_base_config(slippage_bps=0.0))
    trades_hi, _, _, _ = run_intraday_backtest(bars=bars, signals=signals, config=_base_config(slippage_bps=10.0))
    assert float(trades_hi.iloc[0]["net_pnl"]) <= float(trades_lo.iloc[0]["net_pnl"])


def test_max_two_simultaneous_trades_enforced() -> None:
    bars = pd.DataFrame(
        {
            "timestamp": pd.date_range("2024-01-01 00:00:00+00:00", periods=6, freq="5min"),
            "open": [100.0] * 6,
            "high": [100.1] * 6,
            "low": [99.9] * 6,
            "close": [100.0] * 6,
            "volume": [1.0] * 6,
        }
    )
    signals = pd.DataFrame(
        [
            {"signal_time": pd.Timestamp("2024-01-01 00:00:00+00:00"), "side": 1, "stop_price": 99.0, "take_profit_price": 101.0, "rr": 1.0, "strategy_name": "x", "session_tag": "s", "time_exit_utc": pd.NA, "tp_mode": "rr", "meta": {}},
            {"signal_time": pd.Timestamp("2024-01-01 00:00:00+00:00"), "side": 1, "stop_price": 99.0, "take_profit_price": 101.0, "rr": 1.0, "strategy_name": "x", "session_tag": "s", "time_exit_utc": pd.NA, "tp_mode": "rr", "meta": {}},
            {"signal_time": pd.Timestamp("2024-01-01 00:00:00+00:00"), "side": 1, "stop_price": 99.0, "take_profit_price": 101.0, "rr": 1.0, "strategy_name": "x", "session_tag": "s", "time_exit_utc": pd.NA, "tp_mode": "rr", "meta": {}},
        ]
    )
    trades, _, _, _ = run_intraday_backtest(bars=bars, signals=signals, config=_base_config())
    assert len(trades) <= 2
