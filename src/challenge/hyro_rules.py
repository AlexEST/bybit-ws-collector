from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


def _pct_to_fraction(value: float | int | None, default: float) -> float:
    if value is None:
        return default
    value_f = float(value)
    if value_f >= 1.0:
        return value_f / 100.0
    return value_f


@dataclass(frozen=True)
class HyroPhaseRule:
    name: str
    profit_target_pct: float
    profit_target_usdt: float
    min_trading_days: int


@dataclass(frozen=True)
class HyroRiskRules:
    daily_drawdown_pct: float
    max_loss_pct: float
    max_risk_per_position_pct: float
    mandatory_stop_loss: bool
    stop_loss_grace_minutes: int
    profit_distribution_max_daily_contribution_pct: float
    include_unrealized_pnl_in_dd: bool
    daily_reset_timezone: str
    daily_drawdown_mode: str


@dataclass(frozen=True)
class HyroMinTradingDayRule:
    min_notional_pct_initial_balance: float
    min_abs_trade_pnl_pct_of_trade_value: float
    count_by: str


@dataclass(frozen=True)
class HyroSimulationRule:
    mode: str
    window_months: int
    step_months: int
    warmup_days: int


@dataclass(frozen=True)
class HyroChallengeRuleSet:
    name: str
    initial_balance: float
    currency: str
    platform: str
    model: str
    strict_10_days_each_phase: bool
    phase_balance_mode: str
    phase1: HyroPhaseRule
    phase2: HyroPhaseRule
    risk: HyroRiskRules
    min_trading_day: HyroMinTradingDayRule
    simulation: HyroSimulationRule

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "HyroChallengeRuleSet":
        challenge = payload.get("challenge", {})
        rules = payload.get("rules", {})
        min_day = payload.get("min_trading_day", {})
        simulation = payload.get("challenge_simulation", {})

        phase1_payload = payload.get("phase1", challenge.get("phase1", {}))
        phase2_payload = payload.get("phase2", challenge.get("phase2", {}))
        if "phases" in challenge:
            phases = challenge.get("phases", [])
            if len(phases) >= 1:
                phase1_payload = {**phase1_payload, **(phases[0] or {})}
            if len(phases) >= 2:
                phase2_payload = {**phase2_payload, **(phases[1] or {})}

        initial_balance = float(challenge.get("initial_balance", 5000.0))
        strict_10 = bool(challenge.get("strict_10_days_each_phase", False))
        phase1_days_default = 10
        phase2_days_default = 5
        phase1_days = int(challenge.get("phase1_min_trading_days", phase1_payload.get("min_trading_days", phase1_days_default)))
        phase2_days = int(challenge.get("phase2_min_trading_days", phase2_payload.get("min_trading_days", phase2_days_default)))
        if strict_10:
            phase1_days = 10
            phase2_days = 10

        phase1_target_pct = _pct_to_fraction(
            phase1_payload.get("profit_target_pct", challenge.get("phase1_profit_target_pct", 10.0)),
            0.10,
        )
        phase2_target_pct = _pct_to_fraction(
            phase2_payload.get("profit_target_pct", challenge.get("phase2_profit_target_pct", 5.0)),
            0.05,
        )
        phase1_target_usdt = float(phase1_payload.get("profit_target_usdt", initial_balance * phase1_target_pct))
        phase2_target_usdt = float(phase2_payload.get("profit_target_usdt", initial_balance * phase2_target_pct))

        risk_rules = HyroRiskRules(
            daily_drawdown_pct=_pct_to_fraction(rules.get("daily_drawdown_pct", 5.0), 0.05),
            max_loss_pct=_pct_to_fraction(rules.get("max_loss_pct", 10.0), 0.10),
            max_risk_per_position_pct=_pct_to_fraction(rules.get("max_risk_per_position_pct", 3.0), 0.03),
            mandatory_stop_loss=bool(rules.get("mandatory_stop_loss", True)),
            stop_loss_grace_minutes=int(rules.get("stop_loss_grace_minutes", 5)),
            profit_distribution_max_daily_contribution_pct=_pct_to_fraction(
                rules.get("profit_distribution_max_daily_contribution_pct", 40.0),
                0.40,
            ),
            include_unrealized_pnl_in_dd=bool(rules.get("include_unrealized_pnl_in_dd", True)),
            daily_reset_timezone=str(rules.get("daily_reset_timezone", "UTC")),
            daily_drawdown_mode=str(rules.get("daily_drawdown_mode", challenge.get("daily_drawdown_mode", "standard_trailing"))),
        )
        min_day_rules = HyroMinTradingDayRule(
            min_notional_pct_initial_balance=_pct_to_fraction(min_day.get("min_notional_pct_initial_balance", 5.0), 0.05),
            min_abs_trade_pnl_pct_of_trade_value=_pct_to_fraction(min_day.get("min_abs_trade_pnl_pct_of_trade_value", 1.0), 0.01),
            count_by=str(min_day.get("count_by", "exit_day")),
        )
        simulation_rules = HyroSimulationRule(
            mode=str(simulation.get("mode", "rolling_windows")),
            window_months=int(simulation.get("window_months", 6)),
            step_months=int(simulation.get("step_months", 1)),
            warmup_days=int(simulation.get("warmup_days", 400)),
        )

        return cls(
            name=str(challenge.get("name", "hyrotrader_5k_two_step")),
            initial_balance=initial_balance,
            currency=str(challenge.get("currency", "USDT")),
            platform=str(challenge.get("platform", "bybit")),
            model=str(challenge.get("model", "two_step")),
            strict_10_days_each_phase=strict_10,
            phase_balance_mode=str(challenge.get("phase_balance_mode", "reset_each_phase")),
            phase1=HyroPhaseRule(
                name=str(phase1_payload.get("name", "phase1")),
                profit_target_pct=phase1_target_pct,
                profit_target_usdt=phase1_target_usdt,
                min_trading_days=phase1_days,
            ),
            phase2=HyroPhaseRule(
                name=str(phase2_payload.get("name", "phase2")),
                profit_target_pct=phase2_target_pct,
                profit_target_usdt=phase2_target_usdt,
                min_trading_days=phase2_days,
            ),
            risk=risk_rules,
            min_trading_day=min_day_rules,
            simulation=simulation_rules,
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
