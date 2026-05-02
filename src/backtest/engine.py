from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from typing import Any

import numpy as np
import pandas as pd

from src.backtest.execution import close_fill_price, fee_amount, round_quantity, stop_entry_fill_price, stop_exit_fill_price
from src.backtest.metrics import compute_metrics
from src.backtest.portfolio import Portfolio
from src.backtest.risk import (
    EntryRiskDecision,
    RiskConfig,
    break_even_stop_price,
    evaluate_entry_risk,
    funding_percentile_blocks_side,
    should_arm_break_even,
)
from src.strategies.donchian_trend import DonchianTrendConfig, prepare_strategy_frame


@dataclass(frozen=True)
class DataConfig:
    klines_path: str
    funding_path: str
    mark_klines_path: str | None = None
    processed_dir: str = "data/processed"


@dataclass(frozen=True)
class ExecutionConfig:
    exchange: str | None = None
    order_type: str = "taker"
    maker_fee_bps: float | None = None
    taker_fee_bps: float | None = None
    initial_cash: float = 100000.0
    position_size_fraction: float = 1.0
    leverage: float = 1.0
    max_leverage: float | None = None
    risk_per_trade_fraction: float | None = None
    max_firm_risk_per_position_fraction: float | None = None
    max_internal_risk_per_trade_fraction: float | None = None
    stop_must_exist_at_entry: bool = False
    reject_trade_if_stop_risk_exceeds_usdt: float | None = None
    fee_rate: float = 0.0004
    slippage_bps: float = 2.0
    tick_size: float = 0.1
    step_size: float = 0.001
    funding_multiplier: float = 1.0
    price_source_for_signals: str = "last"
    price_source_for_stops: str = "last"
    price_source_for_liquidation: str = "last"
    price_source_for_entries: str = "last"
    price_source_for_exits: str = "last"
    stop_extra_slippage_bps: float = 0.0
    mark_fallback_mode: str = "allow_last_fallback"


@dataclass(frozen=True)
class ReportConfig:
    run_name: str = "run"
    save_processed_dataset: bool = True


@dataclass(frozen=True)
class RiskSettings(RiskConfig):
    pass


@dataclass(frozen=True)
class BacktestConfig:
    symbol: str
    market: str
    timeframe: str
    start: str | None
    end: str | None
    data: DataConfig
    execution: ExecutionConfig
    risk: RiskSettings
    strategy: DonchianTrendConfig
    report: ReportConfig

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "BacktestConfig":
        data_payload = payload.get("data", {})
        execution_payload = payload.get("execution", {})
        risk_payload = payload.get("risk", {})
        strategy_payload = payload.get("strategy", {})
        report_payload = payload.get("report", {})

        data_keys = {item.name for item in fields(DataConfig)}
        execution_keys = {item.name for item in fields(ExecutionConfig)}
        risk_keys = {item.name for item in fields(RiskSettings)}
        strategy_keys = {item.name for item in fields(DonchianTrendConfig)}
        report_keys = {item.name for item in fields(ReportConfig)}

        return cls(
            symbol=payload["symbol"],
            market=payload["market"],
            timeframe=payload["timeframe"],
            start=payload.get("start"),
            end=payload.get("end"),
            data=DataConfig(**{key: value for key, value in data_payload.items() if key in data_keys}),
            execution=ExecutionConfig(**{key: value for key, value in execution_payload.items() if key in execution_keys}),
            risk=RiskSettings(**{key: value for key, value in risk_payload.items() if key in risk_keys}),
            strategy=DonchianTrendConfig(**{key: value for key, value in strategy_payload.items() if key in strategy_keys}),
            report=ReportConfig(**{key: value for key, value in report_payload.items() if key in report_keys}),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BacktestResult:
    signals: pd.DataFrame
    equity_curve: pd.DataFrame
    trades: pd.DataFrame
    funding_ledger: pd.DataFrame
    metrics: dict[str, float]


VALID_PRICE_SOURCES = {"last", "mark"}
VALID_MARK_FALLBACK_MODES = {"allow_last_fallback", "strict_error", "strict_skip_until_full_coverage"}


def _append_action(current: str | float, action: str) -> str:
    if pd.isna(current) or current == "":
        return action
    return f"{current}|{action}"


def _allowed_sides(direction: str, regime_state: int) -> tuple[bool, bool]:
    long_allowed = direction in {"both", "long_only"} and regime_state > 0
    short_allowed = direction in {"both", "short_only"} and regime_state < 0
    return long_allowed, short_allowed


def _initial_stop(fill_price: float, side: int, atr_value: float | None, atr_multiplier: float) -> float | None:
    if atr_value is None or pd.isna(atr_value) or atr_value <= 0.0:
        return None
    if side > 0:
        return fill_price - atr_value * atr_multiplier
    return fill_price + atr_value * atr_multiplier


def _target_quantity(
    config: ExecutionConfig,
    equity: float,
    fill_price: float,
    *,
    initial_stop: float | None = None,
    scale_factor: float = 1.0,
) -> float:
    if equity <= 0.0 or fill_price <= 0.0:
        return 0.0
    leverage = config.leverage
    if config.max_leverage is not None and config.max_leverage > 0.0:
        leverage = min(leverage, config.max_leverage)
    notional = equity * config.position_size_fraction * leverage * scale_factor
    quantity_cap_by_notional = notional / fill_price

    quantity_cap_by_risk = None
    stop_distance = None
    if initial_stop is not None:
        stop_distance = abs(fill_price - initial_stop)
    if stop_distance is not None and stop_distance > 0.0:
        if config.risk_per_trade_fraction is not None and config.risk_per_trade_fraction > 0.0:
            risk_budget = equity * config.risk_per_trade_fraction
            if (
                config.max_internal_risk_per_trade_fraction is not None
                and config.max_internal_risk_per_trade_fraction > 0.0
            ):
                risk_budget = min(risk_budget, equity * config.max_internal_risk_per_trade_fraction)
            if (
                config.max_firm_risk_per_position_fraction is not None
                and config.max_firm_risk_per_position_fraction > 0.0
            ):
                risk_budget = min(risk_budget, config.initial_cash * config.max_firm_risk_per_position_fraction)
            quantity_cap_by_risk = risk_budget / stop_distance
        if config.reject_trade_if_stop_risk_exceeds_usdt is not None and config.reject_trade_if_stop_risk_exceeds_usdt > 0.0:
            quantity_cap_absolute = config.reject_trade_if_stop_risk_exceeds_usdt / stop_distance
            quantity_cap_by_risk = (
                quantity_cap_absolute
                if quantity_cap_by_risk is None
                else min(quantity_cap_by_risk, quantity_cap_absolute)
            )

    raw_quantity = quantity_cap_by_notional
    if quantity_cap_by_risk is not None:
        raw_quantity = min(raw_quantity, quantity_cap_by_risk)
    return round_quantity(raw_quantity, config.step_size)


def _numeric_or_none(value: object) -> float | None:
    if value is None or pd.isna(value):
        return None
    return float(value)


def _compute_funding_percentile_table(
    funding: pd.DataFrame,
    lookback_events: int | None,
    min_observations: int,
) -> pd.DataFrame:
    """Compute look-ahead-safe rolling percentile of realized funding rates.

    Percentile at each funding event is the rank of its rate within the
    strictly-prior `lookback_events` window (closed='left'), normalized to [0, 1].
    Events with fewer than `min_observations` prior samples get NaN — the entry
    filter treats NaN as 'insufficient history, allow trade'.
    """
    if funding.empty or lookback_events is None or lookback_events <= 0:
        return pd.DataFrame(columns=["funding_time", "funding_rate", "funding_percentile"])
    fr = funding.sort_values("funding_time").drop_duplicates(subset=["funding_time"], keep="last").reset_index(drop=True)
    rates = fr["funding_rate"].astype(float).to_numpy()
    n = len(rates)
    pcts = np.full(n, np.nan, dtype=float)
    for i in range(n):
        lo = max(0, i - lookback_events)
        window = rates[lo:i]
        if window.size >= min_observations:
            pcts[i] = float((window < rates[i]).sum()) / float(window.size)
    fr["funding_percentile"] = pcts
    return fr[["funding_time", "funding_rate", "funding_percentile"]]


def _merge_latest_funding_rate(
    frame: pd.DataFrame,
    funding: pd.DataFrame,
    *,
    percentile_lookback_events: int | None = None,
    percentile_min_observations: int = 30,
) -> pd.DataFrame:
    merged = frame.copy().sort_values("open_time").reset_index(drop=True)
    if funding.empty:
        merged["latest_funding_time"] = pd.NaT
        merged["latest_funding_rate"] = pd.NA
        merged["latest_funding_percentile"] = pd.NA
        return merged

    if percentile_lookback_events is not None and percentile_lookback_events > 0:
        latest_funding = _compute_funding_percentile_table(
            funding,
            percentile_lookback_events,
            percentile_min_observations,
        )
    else:
        latest_funding = funding[["funding_time", "funding_rate"]].copy()
        latest_funding = latest_funding.drop_duplicates(subset=["funding_time"], keep="last")
        latest_funding = latest_funding.sort_values("funding_time").reset_index(drop=True)
        latest_funding["funding_percentile"] = pd.NA

    merged = pd.merge_asof(
        merged,
        latest_funding.rename(
            columns={
                "funding_time": "latest_funding_time",
                "funding_rate": "latest_funding_rate",
                "funding_percentile": "latest_funding_percentile",
            }
        ),
        left_on="open_time",
        right_on="latest_funding_time",
        direction="backward",
    )
    return merged


def _validate_price_sources(config: ExecutionConfig) -> None:
    for field in (
        "price_source_for_signals",
        "price_source_for_stops",
        "price_source_for_liquidation",
        "price_source_for_entries",
        "price_source_for_exits",
    ):
        value = getattr(config, field)
        if value not in VALID_PRICE_SOURCES:
            raise ValueError(f"Unsupported {field}: {value}")
    if config.mark_fallback_mode not in VALID_MARK_FALLBACK_MODES:
        raise ValueError(f"Unsupported mark_fallback_mode: {config.mark_fallback_mode}")


def _requires_mark_prices(config: ExecutionConfig) -> bool:
    return any(
        getattr(config, field) == "mark"
        for field in (
            "price_source_for_signals",
            "price_source_for_stops",
            "price_source_for_liquidation",
            "price_source_for_entries",
            "price_source_for_exits",
        )
    )


def _to_utc_timestamp(value: str | pd.Timestamp | None) -> pd.Timestamp | None:
    if value is None or value == "":
        return None
    timestamp = pd.Timestamp(value)
    if timestamp.tzinfo is None:
        return timestamp.tz_localize("UTC")
    return timestamp.tz_convert("UTC")


def _resolve_signal_bars(
    bars: pd.DataFrame,
    mark_bars: pd.DataFrame | None,
    signal_source: str,
    mark_fallback_mode: str,
) -> pd.DataFrame:
    if signal_source == "last":
        return bars
    if mark_bars is None or mark_bars.empty:
        raise ValueError("price_source_for_signals=mark requires mark klines")
    required = {"open_time", "open", "high", "low", "close"}
    missing = required - set(mark_bars.columns)
    if missing:
        raise ValueError(f"Mark bars missing required columns for signal source: {sorted(missing)}")

    mark = mark_bars[["open_time", "open", "high", "low", "close"]].copy()
    mark["open_time"] = pd.to_datetime(mark["open_time"], utc=True, format="mixed")
    for column in ("open", "high", "low", "close"):
        mark[column] = pd.to_numeric(mark[column], errors="coerce")
    mark = mark.sort_values("open_time").drop_duplicates(subset=["open_time"], keep="last")
    mark = mark.rename(
        columns={
            "open": "mark_open",
            "high": "mark_high",
            "low": "mark_low",
            "close": "mark_close",
        }
    )
    merged = bars.merge(mark, on="open_time", how="left")
    missing_mask = merged["mark_open"].isna()
    missing_rows = int(missing_mask.sum())
    if missing_rows > 0 and mark_fallback_mode == "strict_error":
        raise ValueError(f"price_source_for_signals=mark requested but {missing_rows} bars have no mark data.")
    if missing_rows > 0 and mark_fallback_mode in {"allow_last_fallback", "strict_skip_until_full_coverage"}:
        for field in ("open", "high", "low", "close"):
            merged[f"mark_{field}"] = merged[f"mark_{field}"].where(merged[f"mark_{field}"].notna(), merged[field])
    elif missing_rows > 0:
        raise ValueError(f"price_source_for_signals=mark requested but {missing_rows} bars have no mark data.")
    resolved = merged.copy()
    for field in ("open", "high", "low", "close"):
        resolved[field] = resolved[f"mark_{field}"]
    return resolved[bars.columns].copy()


def _attach_mark_price_columns(frame: pd.DataFrame, mark_bars: pd.DataFrame | None) -> pd.DataFrame:
    enriched = frame.copy()
    if mark_bars is None or mark_bars.empty:
        for column in ("open", "high", "low", "close"):
            enriched[f"mark_{column}"] = pd.NA
        enriched["mark_price_fallback"] = True
        return enriched

    required = {"open_time", "open", "high", "low", "close"}
    missing = required - set(mark_bars.columns)
    if missing:
        raise ValueError(f"Mark bars missing required columns: {sorted(missing)}")

    mark = mark_bars[["open_time", "open", "high", "low", "close"]].copy()
    mark = mark.rename(
        columns={
            "open": "mark_open",
            "high": "mark_high",
            "low": "mark_low",
            "close": "mark_close",
        }
    )
    mark["open_time"] = pd.to_datetime(mark["open_time"], utc=True, format="mixed")
    for column in ("mark_open", "mark_high", "mark_low", "mark_close"):
        mark[column] = pd.to_numeric(mark[column], errors="coerce")
    mark = mark.sort_values("open_time").drop_duplicates(subset=["open_time"], keep="last")
    merged = enriched.merge(mark, on="open_time", how="left")
    for column in ("mark_open", "mark_high", "mark_low", "mark_close"):
        if column not in merged.columns:
            merged[column] = pd.NA
    fallback_mask = merged["mark_open"].isna()
    for field in ("open", "high", "low", "close"):
        merged[f"mark_{field}"] = merged[f"mark_{field}"].where(merged[f"mark_{field}"].notna(), merged[field])
    merged["mark_price_fallback"] = fallback_mask
    return merged


def _first_full_coverage_time(frame: pd.DataFrame) -> pd.Timestamp | None:
    if frame.empty:
        return None
    fallback_mask = frame["mark_price_fallback"].fillna(False).astype(bool)
    if not fallback_mask.any():
        return pd.Timestamp(frame["open_time"].iloc[0])
    last_missing_index = int(fallback_mask[fallback_mask].index.max())
    if last_missing_index >= len(frame) - 1:
        return None
    return pd.Timestamp(frame["open_time"].iloc[last_missing_index + 1])


def _resolve_effective_trading_start(
    *,
    frame: pd.DataFrame,
    config: BacktestConfig,
    requested_start: pd.Timestamp,
) -> pd.Timestamp:
    if not _requires_mark_prices(config.execution):
        return requested_start
    if frame.empty:
        return requested_start

    fallback_mask = frame["mark_price_fallback"].fillna(False).astype(bool)
    if int(fallback_mask.sum()) == len(frame):
        raise ValueError("Mark-price replay requested but no mark-price bars were available for this run window.")

    mode = config.execution.mark_fallback_mode
    relevant_mask = frame["open_time"] >= requested_start
    fallback_in_requested = frame[relevant_mask & fallback_mask]
    if mode == "strict_error":
        if not fallback_in_requested.empty:
            first_missing = pd.Timestamp(fallback_in_requested["open_time"].iloc[0]).isoformat()
            raise ValueError(
                f"strict_error mode: missing mark bars after requested start ({first_missing}). "
                "Use strict_skip_until_full_coverage or provide complete mark data."
            )
        return requested_start

    if mode == "strict_skip_until_full_coverage":
        strict_start = _first_full_coverage_time(frame)
        if strict_start is None:
            raise ValueError("strict_skip_until_full_coverage mode: could not find a zero-fallback coverage start.")
        effective_start = max(requested_start, strict_start)
        fallback_after_effective = frame[(frame["open_time"] >= effective_start) & fallback_mask]
        if not fallback_after_effective.empty:
            first_missing = pd.Timestamp(fallback_after_effective["open_time"].iloc[0]).isoformat()
            raise ValueError(
                "strict_skip_until_full_coverage mode failed: fallback remains after computed strict start "
                f"(first missing at {first_missing})."
            )
        return effective_start

    return requested_start


def _source_bar_value(row: pd.Series, source: str, field: str) -> float:
    if source == "mark":
        value = row[f"mark_{field}"]
    else:
        value = row[field]
    return float(value)


def _build_entry_metadata(
    *,
    symbol: str,
    side: int,
    current_equity: float,
    quantity: float,
    fill_price: float,
    signal_price: float,
    initial_stop: float | None,
    row: pd.Series,
    scale_factor: float,
) -> dict[str, object]:
    direction = 1.0 if side > 0 else -1.0
    entry_gap_pct = (fill_price - signal_price) / signal_price * direction if signal_price > 0.0 else None
    position_risk_usdt = None
    position_risk_pct_initial = None
    if initial_stop is not None:
        position_risk_usdt = abs(fill_price - initial_stop) * quantity
        if current_equity > 0.0:
            position_risk_pct_initial = position_risk_usdt / current_equity
    return {
        "symbol": symbol,
        "entry_equity": current_equity,
        "entry_notional": fill_price * quantity,
        "entry_signal_price": signal_price,
        "entry_stop_initial": initial_stop,
        "entry_atr": _numeric_or_none(row["atr_lagged"]),
        "entry_atr_pct": _numeric_or_none(row["atr_lagged_pct"]),
        "entry_regime_state": int(row["regime_state"]),
        "entry_regime_ma": _numeric_or_none(row["regime_ma"]),
        "entry_regime_close": _numeric_or_none(row.get("regime_close")),
        "entry_latest_funding_rate": _numeric_or_none(row.get("latest_funding_rate")),
        "entry_latest_funding_percentile": _numeric_or_none(row.get("latest_funding_percentile")),
        "entry_gap_pct": entry_gap_pct,
        "entry_scale_factor": scale_factor,
        "funding_multiplier": 1.0,
        "position_risk_usdt": position_risk_usdt,
        "position_risk_pct_equity": position_risk_pct_initial,
    }


def _build_trade_row(
    *,
    trade,
    position_snapshot,
    exit_fill: float,
    exit_reason: str,
    row: pd.Series,
    exit_stop_price: float | None,
) -> dict[str, Any]:
    direction = 1.0 if position_snapshot.side > 0 else -1.0
    favorable_price = max(position_snapshot.max_seen_high or position_snapshot.entry_price, exit_fill)
    adverse_price = min(position_snapshot.min_seen_low or position_snapshot.entry_price, exit_fill)
    if position_snapshot.side < 0:
        favorable_price = min(position_snapshot.min_seen_low or position_snapshot.entry_price, exit_fill)
        adverse_price = max(position_snapshot.max_seen_high or position_snapshot.entry_price, exit_fill)

    mfe_pct = (favorable_price - position_snapshot.entry_price) / position_snapshot.entry_price * direction
    mae_pct = (adverse_price - position_snapshot.entry_price) / position_snapshot.entry_price * direction

    trade_row = trade.__dict__.copy()
    trade_row.update(
        {
            "symbol": position_snapshot.metadata.get("symbol"),
            "entry_equity": position_snapshot.metadata.get("entry_equity"),
            "entry_notional": position_snapshot.metadata.get("entry_notional"),
            "entry_signal_price": position_snapshot.metadata.get("entry_signal_price"),
            "entry_stop_initial": position_snapshot.metadata.get("entry_stop_initial"),
            "initial_r_abs": position_snapshot.metadata.get("initial_r_abs"),
            "initial_r_pct": position_snapshot.metadata.get("initial_r_pct"),
            "entry_atr": position_snapshot.metadata.get("entry_atr"),
            "entry_atr_pct": position_snapshot.metadata.get("entry_atr_pct"),
            "entry_regime_state": position_snapshot.metadata.get("entry_regime_state"),
            "entry_regime_ma": position_snapshot.metadata.get("entry_regime_ma"),
            "entry_regime_close": position_snapshot.metadata.get("entry_regime_close"),
            "entry_latest_funding_rate": position_snapshot.metadata.get("entry_latest_funding_rate"),
            "entry_latest_funding_percentile": position_snapshot.metadata.get("entry_latest_funding_percentile"),
            "entry_gap_pct": position_snapshot.metadata.get("entry_gap_pct"),
            "entry_scale_factor": position_snapshot.metadata.get("entry_scale_factor", 1.0),
            "position_risk_usdt": position_snapshot.metadata.get("position_risk_usdt"),
            "position_risk_pct_equity": position_snapshot.metadata.get("position_risk_pct_equity"),
            "exit_stop_price": exit_stop_price,
            "exit_regime_state": int(row["regime_state"]) if not pd.isna(row["regime_state"]) else 0,
            "exit_regime_ma": _numeric_or_none(row["regime_ma"]),
            "exit_regime_close": _numeric_or_none(row.get("regime_close")),
            "exit_atr": _numeric_or_none(row["atr_lagged"]),
            "exit_atr_pct": _numeric_or_none(row["atr_lagged_pct"]),
            "exit_latest_funding_rate": _numeric_or_none(row.get("latest_funding_rate")),
            "exit_latest_funding_percentile": _numeric_or_none(row.get("latest_funding_percentile")),
            "mfe_pct": mfe_pct,
            "mae_pct": mae_pct,
            "mfe_pnl": mfe_pct * position_snapshot.entry_price * position_snapshot.quantity,
            "mae_pnl": mae_pct * position_snapshot.entry_price * position_snapshot.quantity,
            "mfe_r": pd.NA,
            "mae_r": pd.NA,
            "max_seen_high": position_snapshot.max_seen_high,
            "min_seen_low": position_snapshot.min_seen_low,
            "funding_events": position_snapshot.funding_events,
            "break_even_armed": position_snapshot.break_even_armed,
            "exit_reason": exit_reason,
        }
    )
    initial_r_abs = position_snapshot.metadata.get("initial_r_abs")
    if initial_r_abs is not None and initial_r_abs > 0.0:
        trade_row["mfe_r"] = (abs(favorable_price - position_snapshot.entry_price)) / initial_r_abs
        trade_row["mae_r"] = -(abs(adverse_price - position_snapshot.entry_price)) / initial_r_abs
    return trade_row


def run_backtest(
    bars: pd.DataFrame,
    funding: pd.DataFrame,
    config: BacktestConfig,
    *,
    mark_bars: pd.DataFrame | None = None,
    start_trading_at: pd.Timestamp | None = None,
) -> BacktestResult:
    _validate_price_sources(config.execution)
    signal_bars = _resolve_signal_bars(
        bars=bars,
        mark_bars=mark_bars,
        signal_source=config.execution.price_source_for_signals,
        mark_fallback_mode=config.execution.mark_fallback_mode,
    )
    frame = prepare_strategy_frame(bars=signal_bars, base_timeframe=config.timeframe, config=config.strategy)
    frame = _merge_latest_funding_rate(
        frame,
        funding,
        percentile_lookback_events=config.risk.funding_percentile_lookback_events,
        percentile_min_observations=config.risk.funding_percentile_min_observations,
    )
    frame = _attach_mark_price_columns(frame, mark_bars)

    requested_start_ts = start_trading_at or _to_utc_timestamp(config.start) or pd.Timestamp(frame["open_time"].iloc[0])
    effective_start_ts = _resolve_effective_trading_start(
        frame=frame,
        config=config,
        requested_start=requested_start_ts,
    )

    frame["trade_action"] = ""
    frame["trade_price"] = pd.NA
    frame["position_side"] = 0
    frame["position_qty"] = 0.0
    frame["stop_price_live"] = pd.NA
    frame["funding_cash_flow"] = 0.0
    frame["cash"] = config.execution.initial_cash
    frame["equity"] = config.execution.initial_cash
    frame["exposure_notional"] = 0.0
    frame["risk_blocked"] = False
    frame["risk_block_reason"] = ""
    frame["entry_scale_factor"] = 1.0
    frame["signal_source"] = config.execution.price_source_for_signals
    frame["stop_trigger_source"] = config.execution.price_source_for_stops
    frame["liquidation_source"] = config.execution.price_source_for_liquidation
    frame["entry_fill_source"] = config.execution.price_source_for_entries
    frame["exit_fill_source"] = config.execution.price_source_for_exits
    frame["stop_trigger_high"] = pd.NA
    frame["stop_trigger_low"] = pd.NA
    frame["liquidation_high"] = pd.NA
    frame["liquidation_low"] = pd.NA
    frame["mark_fallback_mode"] = config.execution.mark_fallback_mode
    frame["requested_start"] = requested_start_ts
    frame["effective_start"] = effective_start_ts
    frame["trading_enabled"] = False

    portfolio = Portfolio(initial_cash=config.execution.initial_cash)
    trades: list[dict[str, Any]] = []
    funding_ledger: list[dict[str, Any]] = []
    random_block_rng: np.random.Generator | None = None
    if (
        config.risk.random_entry_block_probability is not None
        and config.risk.random_entry_block_probability > 0.0
    ):
        random_block_rng = np.random.default_rng(config.risk.random_entry_block_seed)
    funding_map = {}
    if not funding.empty:
        funding_map = (
            funding.sort_values("funding_time")
            .drop_duplicates(subset=["funding_time"], keep="last")
            .set_index("funding_time")[["funding_rate", "mark_price"]]
            .to_dict("index")
        )

    previous_high: float | None = None
    previous_low: float | None = None
    cooldown_bars_remaining = 0

    for bar_index, row in frame.iterrows():
        timestamp = row["open_time"]
        trading_enabled = timestamp >= effective_start_ts
        bar_open_last = float(row["open"])
        bar_high_last = float(row["high"])
        bar_low_last = float(row["low"])
        bar_close_last = float(row["close"])
        bar_open_entry = _source_bar_value(row, config.execution.price_source_for_entries, "open")
        bar_high_entry = _source_bar_value(row, config.execution.price_source_for_entries, "high")
        bar_low_entry = _source_bar_value(row, config.execution.price_source_for_entries, "low")
        bar_open_stop = _source_bar_value(row, config.execution.price_source_for_stops, "open")
        bar_high_stop = _source_bar_value(row, config.execution.price_source_for_stops, "high")
        bar_low_stop = _source_bar_value(row, config.execution.price_source_for_stops, "low")
        bar_close_exit = _source_bar_value(row, config.execution.price_source_for_exits, "close")
        liq_high = _source_bar_value(row, config.execution.price_source_for_liquidation, "high")
        liq_low = _source_bar_value(row, config.execution.price_source_for_liquidation, "low")
        frame.at[bar_index, "stop_trigger_high"] = bar_high_stop
        frame.at[bar_index, "stop_trigger_low"] = bar_low_stop
        frame.at[bar_index, "liquidation_high"] = liq_high
        frame.at[bar_index, "liquidation_low"] = liq_low
        frame.at[bar_index, "trading_enabled"] = bool(trading_enabled)

        if portfolio.position.is_open and timestamp in funding_map:
            funding_event = funding_map[timestamp]
            funding_mark_price = funding_event["mark_price"]
            if pd.isna(funding_mark_price):
                funding_mark_price = bar_open_last
            cash_flow = portfolio.apply_funding(
                timestamp=timestamp,
                funding_rate=float(funding_event["funding_rate"]),
                mark_price=float(funding_mark_price),
            )
            frame.at[bar_index, "funding_cash_flow"] = cash_flow
            funding_ledger.append(
                {
                    "timestamp": timestamp,
                    "trade_id": portfolio.position.trade_id,
                    "side": portfolio.position.side_name,
                    "quantity": portfolio.position.quantity,
                    "funding_rate": float(funding_event["funding_rate"]),
                    "mark_price": float(funding_mark_price),
                    "cash_flow": cash_flow,
                }
            )

        exited_this_bar = False
        if portfolio.position.is_open:
            if portfolio.position.side > 0:
                position_snapshot = portfolio.position
                if previous_high is not None:
                    portfolio.position.high_watermark = max(portfolio.position.high_watermark or previous_high, previous_high)
                if portfolio.position.entry_bar_index != bar_index and portfolio.position.high_watermark is not None:
                    atr_value = row["atr_lagged"]
                    if pd.notna(atr_value):
                        trailing_candidate = portfolio.position.high_watermark - float(atr_value) * config.strategy.atr_multiplier
                        portfolio.update_long_stop(trailing_candidate)
                if should_arm_break_even(
                    side=portfolio.position.side,
                    entry_price=portfolio.position.entry_price,
                    initial_stop=position_snapshot.metadata.get("entry_stop_initial"),
                    max_seen_high=portfolio.position.max_seen_high,
                    min_seen_low=portfolio.position.min_seen_low,
                    bars_since_entry=bar_index - portfolio.position.entry_bar_index,
                    risk=config.risk,
                    break_even_after_mfe_pct=config.risk.break_even_after_mfe_pct,
                    break_even_apply_to=config.risk.break_even_apply_to,
                ):
                    portfolio.update_long_stop(
                        break_even_stop_price(
                            side=portfolio.position.side,
                            entry_price=portfolio.position.entry_price,
                            initial_stop=position_snapshot.metadata.get("entry_stop_initial"),
                            risk=config.risk,
                        )
                    )
                    portfolio.position.break_even_armed = True
                if portfolio.position.stop_price is not None and portfolio.position.entry_bar_index != bar_index:
                    exit_stop_price = position_snapshot.stop_price
                    exit_fill = stop_exit_fill_price(
                        position_side="long",
                        stop_price=float(position_snapshot.stop_price),
                        bar_open=bar_open_stop,
                        bar_high=bar_high_stop,
                        bar_low=bar_low_stop,
                        tick_size=config.execution.tick_size,
                        slippage_bps=config.execution.slippage_bps,
                        stop_extra_slippage_bps=config.execution.stop_extra_slippage_bps,
                    )
                    if exit_fill is not None:
                        exit_fee = fee_amount(exit_fill * position_snapshot.quantity, config.execution.fee_rate)
                        trade = portfolio.exit(
                            fill_price=exit_fill,
                            fee_paid=exit_fee,
                            timestamp=timestamp,
                            bar_index=bar_index,
                            reason="atr_stop",
                        )
                        trades.append(
                            _build_trade_row(
                                trade=trade,
                                position_snapshot=position_snapshot,
                                exit_fill=exit_fill,
                                exit_reason="atr_stop",
                                row=row,
                                exit_stop_price=exit_stop_price,
                            )
                        )
                        frame.at[bar_index, "trade_action"] = _append_action(frame.at[bar_index, "trade_action"], "exit_long")
                        frame.at[bar_index, "trade_price"] = exit_fill
                        if trade.net_pnl < 0.0 and config.risk.cooldown_bars_after_loss > 0:
                            cooldown_bars_remaining = config.risk.cooldown_bars_after_loss
                        exited_this_bar = True
            else:
                position_snapshot = portfolio.position
                if previous_low is not None:
                    portfolio.position.low_watermark = min(portfolio.position.low_watermark or previous_low, previous_low)
                if portfolio.position.entry_bar_index != bar_index and portfolio.position.low_watermark is not None:
                    atr_value = row["atr_lagged"]
                    if pd.notna(atr_value):
                        trailing_candidate = portfolio.position.low_watermark + float(atr_value) * config.strategy.atr_multiplier
                        portfolio.update_short_stop(trailing_candidate)
                if should_arm_break_even(
                    side=portfolio.position.side,
                    entry_price=portfolio.position.entry_price,
                    initial_stop=position_snapshot.metadata.get("entry_stop_initial"),
                    max_seen_high=portfolio.position.max_seen_high,
                    min_seen_low=portfolio.position.min_seen_low,
                    bars_since_entry=bar_index - portfolio.position.entry_bar_index,
                    risk=config.risk,
                    break_even_after_mfe_pct=config.risk.break_even_after_mfe_pct,
                    break_even_apply_to=config.risk.break_even_apply_to,
                ):
                    portfolio.update_short_stop(
                        break_even_stop_price(
                            side=portfolio.position.side,
                            entry_price=portfolio.position.entry_price,
                            initial_stop=position_snapshot.metadata.get("entry_stop_initial"),
                            risk=config.risk,
                        )
                    )
                    portfolio.position.break_even_armed = True
                if portfolio.position.stop_price is not None and portfolio.position.entry_bar_index != bar_index:
                    exit_stop_price = position_snapshot.stop_price
                    exit_fill = stop_exit_fill_price(
                        position_side="short",
                        stop_price=float(position_snapshot.stop_price),
                        bar_open=bar_open_stop,
                        bar_high=bar_high_stop,
                        bar_low=bar_low_stop,
                        tick_size=config.execution.tick_size,
                        slippage_bps=config.execution.slippage_bps,
                        stop_extra_slippage_bps=config.execution.stop_extra_slippage_bps,
                    )
                    if exit_fill is not None:
                        exit_fee = fee_amount(exit_fill * position_snapshot.quantity, config.execution.fee_rate)
                        trade = portfolio.exit(
                            fill_price=exit_fill,
                            fee_paid=exit_fee,
                            timestamp=timestamp,
                            bar_index=bar_index,
                            reason="atr_stop",
                        )
                        trades.append(
                            _build_trade_row(
                                trade=trade,
                                position_snapshot=position_snapshot,
                                exit_fill=exit_fill,
                                exit_reason="atr_stop",
                                row=row,
                                exit_stop_price=exit_stop_price,
                            )
                        )
                        frame.at[bar_index, "trade_action"] = _append_action(frame.at[bar_index, "trade_action"], "exit_short")
                        frame.at[bar_index, "trade_price"] = exit_fill
                        if trade.net_pnl < 0.0 and config.risk.cooldown_bars_after_loss > 0:
                            cooldown_bars_remaining = config.risk.cooldown_bars_after_loss
                        exited_this_bar = True

        if not portfolio.position.is_open and not exited_this_bar and trading_enabled:
            long_allowed, short_allowed = _allowed_sides(config.strategy.direction, int(row["regime_state"]))
            current_equity = portfolio.equity(bar_open_last)
            risk_decision = evaluate_entry_risk(
                atr_pct=_numeric_or_none(row["atr_lagged_pct"]),
                latest_funding_rate=_numeric_or_none(row.get("latest_funding_rate")),
                cooldown_bars_remaining=cooldown_bars_remaining,
                risk=config.risk,
            )
            frame.at[bar_index, "entry_scale_factor"] = risk_decision.scale_factor
            latest_funding_percentile = _numeric_or_none(row.get("latest_funding_percentile"))
            funding_long_blocked, funding_long_reason = funding_percentile_blocks_side(
                side=1,
                percentile=latest_funding_percentile,
                risk=config.risk,
            )
            funding_short_blocked, funding_short_reason = funding_percentile_blocks_side(
                side=-1,
                percentile=latest_funding_percentile,
                risk=config.risk,
            )
            random_long_blocked = False
            random_short_blocked = False
            if random_block_rng is not None:
                p = float(config.risk.random_entry_block_probability or 0.0)
                random_long_blocked = bool(random_block_rng.random() < p)
                random_short_blocked = bool(random_block_rng.random() < p)
            if long_allowed and pd.notna(row["donchian_upper"]):
                if not risk_decision.allowed:
                    frame.at[bar_index, "risk_blocked"] = True
                    frame.at[bar_index, "risk_block_reason"] = "|".join(risk_decision.reasons)
                elif funding_long_blocked:
                    frame.at[bar_index, "risk_blocked"] = True
                    frame.at[bar_index, "risk_block_reason"] = _append_action(
                        frame.at[bar_index, "risk_block_reason"],
                        funding_long_reason,
                    )
                elif random_long_blocked:
                    frame.at[bar_index, "risk_blocked"] = True
                    frame.at[bar_index, "risk_block_reason"] = _append_action(
                        frame.at[bar_index, "risk_block_reason"],
                        f"random_block_long(p={config.risk.random_entry_block_probability:.3f})",
                    )
                else:
                    entry_signal_price = float(row["donchian_upper"])
                    initial_stop = _initial_stop(entry_signal_price, 1, row["atr_lagged"], config.strategy.atr_multiplier)
                    if config.execution.stop_must_exist_at_entry and initial_stop is None:
                        frame.at[bar_index, "risk_blocked"] = True
                        frame.at[bar_index, "risk_block_reason"] = _append_action(
                            frame.at[bar_index, "risk_block_reason"],
                            "missing_initial_stop",
                        )
                        continue
                    entry_fill = stop_entry_fill_price(
                        side="buy",
                        stop_price=entry_signal_price,
                        bar_open=bar_open_entry,
                        bar_high=bar_high_entry,
                        bar_low=bar_low_entry,
                        tick_size=config.execution.tick_size,
                        slippage_bps=config.execution.slippage_bps,
                    )
                    if entry_fill is not None:
                        initial_stop = _initial_stop(entry_fill, 1, row["atr_lagged"], config.strategy.atr_multiplier)
                        quantity = _target_quantity(
                            config.execution,
                            current_equity,
                            entry_fill,
                            initial_stop=initial_stop,
                            scale_factor=risk_decision.scale_factor,
                        )
                        if quantity > 0.0:
                            entry_fee = fee_amount(entry_fill * quantity, config.execution.fee_rate)
                            initial_r_abs = abs(entry_fill - initial_stop) if initial_stop is not None else None
                            portfolio.enter(
                                side=1,
                                quantity=quantity,
                                fill_price=entry_fill,
                                fee_paid=entry_fee,
                                timestamp=timestamp,
                                bar_index=bar_index,
                                initial_stop=initial_stop,
                                metadata=_build_entry_metadata(
                                    symbol=config.symbol,
                                    side=1,
                                    current_equity=current_equity,
                                    quantity=quantity,
                                    fill_price=entry_fill,
                                    signal_price=entry_signal_price,
                                    initial_stop=initial_stop,
                                    row=row,
                                    scale_factor=risk_decision.scale_factor,
                                )
                                | {
                                    "initial_r_abs": initial_r_abs,
                                    "initial_r_pct": (initial_r_abs / entry_fill) if initial_r_abs is not None and entry_fill > 0.0 else None,
                                    "funding_multiplier": config.execution.funding_multiplier,
                                },
                            )
                            frame.at[bar_index, "trade_action"] = _append_action(frame.at[bar_index, "trade_action"], "enter_long")
                            frame.at[bar_index, "trade_price"] = entry_fill
                            frame.at[bar_index, "entry_scale_factor"] = risk_decision.scale_factor
            elif short_allowed and pd.notna(row["donchian_lower"]):
                if not risk_decision.allowed:
                    frame.at[bar_index, "risk_blocked"] = True
                    frame.at[bar_index, "risk_block_reason"] = "|".join(risk_decision.reasons)
                elif funding_short_blocked:
                    frame.at[bar_index, "risk_blocked"] = True
                    frame.at[bar_index, "risk_block_reason"] = _append_action(
                        frame.at[bar_index, "risk_block_reason"],
                        funding_short_reason,
                    )
                elif random_short_blocked:
                    frame.at[bar_index, "risk_blocked"] = True
                    frame.at[bar_index, "risk_block_reason"] = _append_action(
                        frame.at[bar_index, "risk_block_reason"],
                        f"random_block_short(p={config.risk.random_entry_block_probability:.3f})",
                    )
                else:
                    entry_signal_price = float(row["donchian_lower"])
                    initial_stop = _initial_stop(entry_signal_price, -1, row["atr_lagged"], config.strategy.atr_multiplier)
                    if config.execution.stop_must_exist_at_entry and initial_stop is None:
                        frame.at[bar_index, "risk_blocked"] = True
                        frame.at[bar_index, "risk_block_reason"] = _append_action(
                            frame.at[bar_index, "risk_block_reason"],
                            "missing_initial_stop",
                        )
                        continue
                    entry_fill = stop_entry_fill_price(
                        side="sell",
                        stop_price=entry_signal_price,
                        bar_open=bar_open_entry,
                        bar_high=bar_high_entry,
                        bar_low=bar_low_entry,
                        tick_size=config.execution.tick_size,
                        slippage_bps=config.execution.slippage_bps,
                    )
                    if entry_fill is not None:
                        initial_stop = _initial_stop(entry_fill, -1, row["atr_lagged"], config.strategy.atr_multiplier)
                        quantity = _target_quantity(
                            config.execution,
                            current_equity,
                            entry_fill,
                            initial_stop=initial_stop,
                            scale_factor=risk_decision.scale_factor,
                        )
                        if quantity > 0.0:
                            entry_fee = fee_amount(entry_fill * quantity, config.execution.fee_rate)
                            initial_r_abs = abs(entry_fill - initial_stop) if initial_stop is not None else None
                            portfolio.enter(
                                side=-1,
                                quantity=quantity,
                                fill_price=entry_fill,
                                fee_paid=entry_fee,
                                timestamp=timestamp,
                                bar_index=bar_index,
                                initial_stop=initial_stop,
                                metadata=_build_entry_metadata(
                                    symbol=config.symbol,
                                    side=-1,
                                    current_equity=current_equity,
                                    quantity=quantity,
                                    fill_price=entry_fill,
                                    signal_price=entry_signal_price,
                                    initial_stop=initial_stop,
                                    row=row,
                                    scale_factor=risk_decision.scale_factor,
                                )
                                | {
                                    "initial_r_abs": initial_r_abs,
                                    "initial_r_pct": (initial_r_abs / entry_fill) if initial_r_abs is not None and entry_fill > 0.0 else None,
                                    "funding_multiplier": config.execution.funding_multiplier,
                                },
                            )
                            frame.at[bar_index, "trade_action"] = _append_action(frame.at[bar_index, "trade_action"], "enter_short")
                            frame.at[bar_index, "trade_price"] = entry_fill
                            frame.at[bar_index, "entry_scale_factor"] = risk_decision.scale_factor

        frame.at[bar_index, "position_side"] = portfolio.position.side
        frame.at[bar_index, "position_qty"] = portfolio.position.quantity
        frame.at[bar_index, "stop_price_live"] = portfolio.position.stop_price
        frame.at[bar_index, "cash"] = portfolio.cash
        frame.at[bar_index, "equity"] = portfolio.equity(bar_close_last)
        frame.at[bar_index, "exposure_notional"] = portfolio.exposure_notional(bar_close_last)

        if portfolio.position.is_open and portfolio.position.entry_bar_index != bar_index:
            portfolio.position.max_seen_high = max(portfolio.position.max_seen_high or portfolio.position.entry_price, liq_high)
            portfolio.position.min_seen_low = min(portfolio.position.min_seen_low or portfolio.position.entry_price, liq_low)

        if not portfolio.position.is_open and cooldown_bars_remaining > 0 and not exited_this_bar:
            cooldown_bars_remaining -= 1

        previous_high = bar_high_last
        previous_low = bar_low_last

    if portfolio.position.is_open:
        last_index = frame.index[-1]
        last_row = frame.iloc[-1]
        position_snapshot = portfolio.position
        exit_side = "sell" if portfolio.position.side > 0 else "buy"
        final_fill = close_fill_price(
            price=_source_bar_value(last_row, config.execution.price_source_for_exits, "close"),
            side=exit_side,
            tick_size=config.execution.tick_size,
            slippage_bps=config.execution.slippage_bps,
        )
        final_fee = fee_amount(final_fill * position_snapshot.quantity, config.execution.fee_rate)
        trade = portfolio.exit(
            fill_price=final_fill,
            fee_paid=final_fee,
            timestamp=last_row["close_time"],
            bar_index=len(frame),
            reason="end_of_test",
        )
        trades.append(
            _build_trade_row(
                trade=trade,
                position_snapshot=position_snapshot,
                exit_fill=final_fill,
                exit_reason="end_of_test",
                row=last_row,
                exit_stop_price=position_snapshot.stop_price,
            )
        )
        frame.at[last_index, "trade_action"] = _append_action(frame.at[last_index, "trade_action"], "final_exit")
        frame.at[last_index, "trade_price"] = final_fill
        frame.at[last_index, "cash"] = portfolio.cash
        frame.at[last_index, "equity"] = portfolio.equity(float(last_row["close"]))
        frame.at[last_index, "position_side"] = portfolio.position.side
        frame.at[last_index, "position_qty"] = portfolio.position.quantity
        frame.at[last_index, "stop_price_live"] = portfolio.position.stop_price
        frame.at[last_index, "exposure_notional"] = 0.0

    equity_curve = frame[["open_time", "equity", "cash", "exposure_notional"]].copy()
    equity_curve = equity_curve.rename(columns={"open_time": "timestamp"})
    trades_df = pd.DataFrame(trades)
    funding_df = pd.DataFrame(funding_ledger)
    metrics = compute_metrics(equity_curve=equity_curve, trades=trades_df, timeframe=config.timeframe)
    fallback_mask = (
        frame["mark_price_fallback"].fillna(False).astype(bool)
        if "mark_price_fallback" in frame.columns
        else pd.Series(False, index=frame.index)
    )
    requires_mark = _requires_mark_prices(config.execution)
    fallback_from_requested = int(((frame["open_time"] >= requested_start_ts) & fallback_mask).sum()) if requires_mark else 0
    fallback_from_effective = int(((frame["open_time"] >= effective_start_ts) & fallback_mask).sum()) if requires_mark else 0
    metrics["mark_fallback_mode"] = config.execution.mark_fallback_mode
    metrics["mark_fallback_bars"] = float(fallback_from_effective)
    metrics["mark_fallback_bars_from_requested"] = float(fallback_from_requested)
    metrics["requested_start"] = requested_start_ts.isoformat()
    metrics["effective_start"] = effective_start_ts.isoformat()
    return BacktestResult(
        signals=frame,
        equity_curve=equity_curve,
        trades=trades_df,
        funding_ledger=funding_df,
        metrics=metrics,
    )
