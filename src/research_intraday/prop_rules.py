from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class PropRuleState:
    initial_equity: float
    daily_drawdown_stop_pct: float
    total_drawdown_stop_pct: float
    daily_reset_timezone: str = "UTC"
    include_unrealized_pnl: bool = True
    trading_enabled_today: bool = True
    trading_enabled_total: bool = True
    current_day: pd.Timestamp | None = None
    daily_equity_peak: float = 0.0
    daily_dd_stop_count: int = 0
    total_dd_stop_triggered: bool = False

    def update(self, timestamp: pd.Timestamp, equity: float) -> dict[str, float | bool]:
        day = timestamp.floor("D")
        if self.current_day is None or day != self.current_day:
            self.current_day = day
            self.daily_equity_peak = equity
            if self.trading_enabled_total:
                self.trading_enabled_today = True
        if equity > self.daily_equity_peak:
            self.daily_equity_peak = equity

        daily_drawdown_pct = 0.0
        if self.daily_equity_peak > 0.0:
            daily_drawdown_pct = max(0.0, (self.daily_equity_peak - equity) / self.daily_equity_peak * 100.0)
        total_drawdown_pct = max(0.0, (self.initial_equity - equity) / self.initial_equity * 100.0)

        daily_stop_now = False
        total_stop_now = False
        if self.trading_enabled_today and daily_drawdown_pct >= self.daily_drawdown_stop_pct:
            self.trading_enabled_today = False
            self.daily_dd_stop_count += 1
            daily_stop_now = True
        if self.trading_enabled_total and total_drawdown_pct >= self.total_drawdown_stop_pct:
            self.trading_enabled_total = False
            self.trading_enabled_today = False
            self.total_dd_stop_triggered = True
            total_stop_now = True

        return {
            "daily_drawdown_pct": daily_drawdown_pct,
            "total_drawdown_pct": total_drawdown_pct,
            "daily_equity_peak": self.daily_equity_peak,
            "trading_enabled_today": self.trading_enabled_today,
            "trading_enabled_total": self.trading_enabled_total,
            "daily_stop_now": daily_stop_now,
            "total_stop_now": total_stop_now,
        }
