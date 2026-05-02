from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import yaml

from src.backtest.metrics import metrics_frame
from src.backtest.run_backtest import execute_backtest_from_frames
from src.reports.common import MARK_PRICE_WARNING, write_markdown
from src.reports.liquidation_safety import build_liquidation_safety_report
from src.reports.report import create_run_dir
from src.research.common import apply_overrides, iter_grid, load_base_data, slice_dataframe, slugify


def compute_yearly_diagnostics(equity_curve: pd.DataFrame) -> dict[str, Any]:
    if equity_curve.empty:
        return {
            "worst_year": pd.NA,
            "worst_year_return": pd.NA,
            "positive_years": 0,
        }
    frame = equity_curve[["timestamp", "equity"]].copy()
    frame["year"] = frame["timestamp"].dt.year
    grouped = frame.groupby("year").agg(start_equity=("equity", "first"), end_equity=("equity", "last")).reset_index()
    grouped["year_return"] = grouped["end_equity"] / grouped["start_equity"] - 1.0
    worst_row = grouped.sort_values("year_return").iloc[0]
    positive_years = int((grouped["year_return"] > 0.0).sum())
    return {
        "worst_year": int(worst_row["year"]),
        "worst_year_return": float(worst_row["year_return"]),
        "positive_years": positive_years,
    }


def aggregate_validation_summary(summary: pd.DataFrame, group_column: str) -> pd.DataFrame:
    if summary.empty or group_column not in summary.columns:
        return pd.DataFrame()

    carry_columns = [column for column in summary.columns if "." in column]
    aggregation: dict[str, Any] = {
        "runs": ("run_dir", "size"),
        "mean_total_return": ("total_return", "mean"),
        "median_total_return": ("total_return", "median"),
        "mean_sharpe": ("sharpe", "mean"),
        "median_sharpe": ("sharpe", "median"),
        "positive_return_rate": ("total_return", lambda values: (values > 0.0).mean()),
        "worst_max_drawdown": ("max_drawdown", "min"),
        "mean_trade_count": ("trades", "mean"),
    }
    for column in carry_columns:
        aggregation[column] = (column, "first")

    grouped = summary.groupby(group_column).agg(**aggregation).reset_index()
    return grouped.sort_values(group_column).reset_index(drop=True)


def sort_summary_frame(summary: pd.DataFrame, sort_by: str | None) -> pd.DataFrame:
    if summary.empty or not sort_by or sort_by not in summary.columns:
        return summary
    ascending = "drawdown" in sort_by.lower()
    return summary.sort_values(sort_by, ascending=ascending).reset_index(drop=True)


def normalize_periods(validation_payload: dict[str, Any]) -> list[dict[str, Any]]:
    periods = validation_payload.get("periods")
    if periods is None:
        return [{"name": "full_sample", "start": None, "end": None}]
    if isinstance(periods, dict):
        return [
            {
                "name": name,
                "start": spec.get("start"),
                "end": spec.get("end"),
            }
            for name, spec in periods.items()
        ]
    return [
        {
            "name": period["name"],
            "start": period.get("start"),
            "end": period.get("end"),
        }
        for period in periods
    ]


def build_scenarios(validation_payload: dict[str, Any]) -> list[dict[str, Any]]:
    scenarios_payload = validation_payload.get("scenarios")
    configs_payload = validation_payload.get("configs")
    grid_payload = validation_payload.get("grid")
    base_config = validation_payload.get("base_config")

    if configs_payload:
        grid_variants = iter_grid(grid_payload) if grid_payload else [{}]
        scenarios: list[dict[str, Any]] = []
        for config_name, config_spec in configs_payload.items():
            config_path = config_spec["path"] if isinstance(config_spec, dict) else config_spec
            config_overrides = config_spec.get("overrides", {}) if isinstance(config_spec, dict) else {}
            for index, overrides in enumerate(grid_variants, start=1):
                scenario_name = config_name if len(grid_variants) == 1 else f"{config_name}_combo_{index:03d}"
                merged_overrides = dict(config_overrides)
                merged_overrides.update(overrides)
                scenarios.append(
                    {
                        "name": scenario_name,
                        "config_name": config_name,
                        "config_path": config_path,
                        "overrides": merged_overrides,
                    }
                )
        return scenarios

    if scenarios_payload is not None:
        scenarios: list[dict[str, Any]] = []
        if isinstance(scenarios_payload, dict):
            for scenario_name, scenario_spec in scenarios_payload.items():
                scenario_spec = scenario_spec or {}
                scenarios.append(
                    {
                        "name": scenario_name,
                        "config_name": scenario_name,
                        "config_path": scenario_spec.get("config", base_config),
                        "overrides": scenario_spec.get("overrides", {}),
                    }
                )
            return scenarios

        for scenario in scenarios_payload:
            scenarios.append(
                {
                    "name": scenario["name"],
                    "config_name": scenario.get("config_name", scenario["name"]),
                    "config_path": scenario.get("config", base_config),
                    "overrides": scenario.get("overrides", {}),
                }
            )
        return scenarios

    if grid_payload:
        scenarios = []
        for index, overrides in enumerate(iter_grid(grid_payload), start=1):
            scenarios.append(
                {
                    "name": f"combo_{index:03d}",
                    "config_name": "base_config",
                    "config_path": base_config,
                    "overrides": overrides,
                }
            )
        return scenarios

    raise ValueError("Validation config must contain 'scenarios', 'configs', or 'grid'")


def _load_data_cache(
    config_paths: list[Path],
) -> dict[str, tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame | None]]:
    cache: dict[str, tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame | None]] = {}
    for path in config_paths:
        key = str(path)
        if key not in cache:
            cache[key] = load_base_data(path)
    return cache


def _write_summary_alias(
    validation_root: Path,
    validation_path: Path,
    summary: pd.DataFrame,
    *,
    export_summary_filename: str | None = None,
) -> Path:
    alias_name = validation_path.stem
    if alias_name.startswith("btc_"):
        alias_name = alias_name[4:]
    if alias_name == "defensive_ablation":
        alias_name = "ablation"
    if export_summary_filename:
        alias_path = validation_root / export_summary_filename
    else:
        alias_path = validation_root / f"{alias_name}_summary.csv"

    export = summary.copy()
    export = export.rename(
        columns={
            "scenario_name": "scenario",
            "execution.taker_fee_bps": "fee_bps",
            "execution.slippage_bps": "slippage_bps",
            "execution.funding_multiplier": "funding_multiplier",
            "execution.stop_extra_slippage_bps": "stop_extra_slippage_bps",
            "win_rate": "winrate",
            "avg_exposure": "exposure",
        }
    )
    export.to_csv(alias_path, index=False)
    return alias_path


def _render_heatmap(ax, pivot: pd.DataFrame, title: str) -> None:
    if pivot.empty:
        ax.set_title(title)
        ax.text(0.5, 0.5, "No data", ha="center", va="center")
        ax.axis("off")
        return

    image = ax.imshow(pivot.values, aspect="auto", cmap="viridis")
    ax.set_title(title)
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([f"{value:g}" for value in pivot.columns])
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels([f"{value:g}" for value in pivot.index])
    ax.set_xlabel("Slippage (bps)")
    ax.set_ylabel("Fee (bps)")
    for row_idx in range(len(pivot.index)):
        for col_idx in range(len(pivot.columns)):
            value = pivot.iloc[row_idx, col_idx]
            label = "nan" if pd.isna(value) else f"{value:.2f}"
            ax.text(col_idx, row_idx, label, ha="center", va="center", color="white", fontsize=8)
    plt.colorbar(image, ax=ax, fraction=0.046, pad=0.04)


def _save_execution_heatmaps(summary: pd.DataFrame, validation_root: Path) -> None:
    fee_column = "execution.taker_fee_bps" if "execution.taker_fee_bps" in summary.columns else None
    slippage_column = "execution.slippage_bps" if "execution.slippage_bps" in summary.columns else None
    if not fee_column or not slippage_column or "config_name" not in summary.columns:
        return

    heatmap_dir = validation_root / "heatmaps"
    heatmap_dir.mkdir(parents=True, exist_ok=True)
    metrics = {
        "cagr": "CAGR",
        "sharpe": "Sharpe",
        "max_drawdown": "Max Drawdown",
        "profit_factor": "Profit Factor",
    }

    config_names = sorted(summary["config_name"].dropna().unique().tolist())
    for metric, label in metrics.items():
        figure, axes = plt.subplots(1, len(config_names), figsize=(7 * len(config_names), 5), squeeze=False)
        for idx, config_name in enumerate(config_names):
            subset = summary[summary["config_name"] == config_name]
            pivot = subset.pivot_table(
                index=fee_column,
                columns=slippage_column,
                values=metric,
                aggfunc="mean",
            ).sort_index().sort_index(axis=1)
            _render_heatmap(axes[0][idx], pivot, f"{config_name}: {label}")
        figure.tight_layout()
        figure.savefig(heatmap_dir / f"{metric}.png", dpi=150)
        plt.close(figure)


def _generic_summary_lines(summary: pd.DataFrame, validation_payload: dict[str, Any]) -> list[str]:
    if summary.empty:
        return [
            "# Validation Summary",
            "",
            "No validation runs were produced.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]

    best_row = summary.sort_values("total_return", ascending=False).iloc[0]
    lines = [
        "# Validation Summary",
        "",
        f"- Runs: `{len(summary)}`",
        f"- Best run: `{best_row['scenario_name']}` in `{best_row['period_name']}` with total return `{best_row['total_return']:.2%}`",
        f"- Median Sharpe: `{summary['sharpe'].median():.3f}`",
        f"- Worst max drawdown: `{summary['max_drawdown'].min():.2%}`",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]
    return lines


def _holdout_summary_lines(summary: pd.DataFrame) -> list[str]:
    pivot_return = summary.pivot_table(index="period_name", columns="scenario_name", values="total_return", aggfunc="first")
    lines = [
        "# Post-2022 Holdout",
        "",
    ]
    if {"baseline", "defensive_combo"}.issubset(pivot_return.columns):
        for period_name, row in pivot_return.iterrows():
            baseline = row["baseline"]
            defensive = row["defensive_combo"]
            verdict = "helps" if defensive > baseline else "does not help"
            lines.append(
                f"- `{period_name}`: defensive `{verdict}` with return delta `{(defensive - baseline):.2%}`."
            )
    else:
        lines.append("- Baseline and defensive_combo rows were not both available for all holdout periods.")
    lines.extend(
        [
            "",
            "Defensive combo was created after diagnosing 2022, so better 2022 behavior is not independent evidence of edge. The relevant test is whether the advantage survives on 2023+ holdouts.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def _execution_stress_summary_lines(summary: pd.DataFrame) -> list[str]:
    lines = [
        "# Execution Stress",
        "",
    ]
    fee_column = "execution.taker_fee_bps"
    slippage_column = "execution.slippage_bps"
    if {"baseline", "defensive_combo"}.issubset(set(summary["config_name"].unique().tolist())):
        merged = summary.pivot_table(
            index=[fee_column, slippage_column],
            columns="config_name",
            values=["total_return", "max_drawdown", "sharpe"],
            aggfunc="first",
        )
        if ("total_return", "baseline") in merged.columns and ("total_return", "defensive_combo") in merged.columns:
            delta = merged[("total_return", "defensive_combo")] - merged[("total_return", "baseline")]
            lines.append(
                f"- Defensive beats baseline in `{int((delta > 0.0).sum())}` of `{len(delta)}` fee/slippage cells."
            )
        attractive = summary[
            (summary["cagr"] > 0.0)
            & (summary["sharpe"] >= 0.75)
            & (summary["profit_factor"] > 1.0)
        ]
        if not attractive.empty:
            worst_case = attractive.sort_values([fee_column, slippage_column], ascending=[False, False]).iloc[0]
            lines.append(
                f"- Using a pragmatic cutoff of CAGR > 0, Sharpe >= 0.75, Profit Factor > 1.0, the strategy remains attractive up to fee `{worst_case[fee_column]:.1f}` bps and slippage `{worst_case[slippage_column]:.1f}` bps for `{worst_case['config_name']}`."
            )
    lines.extend(
        [
            "",
            "Higher slippage shifts entry and stop execution against the strategy without changing alpha signals, so this matrix is a direct execution-realism check rather than a re-optimization step.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def _funding_stress_summary_lines(summary: pd.DataFrame) -> list[str]:
    lines = [
        "# Funding Stress",
        "",
    ]
    if "execution.funding_multiplier" in summary.columns:
        for config_name, group in summary.groupby("config_name"):
            group = group.sort_values("execution.funding_multiplier")
            base = group[group["execution.funding_multiplier"] == 1.0]
            zero = group[group["execution.funding_multiplier"] == 0.0]
            doubled = group[group["execution.funding_multiplier"] == 2.0]
            if not base.empty and not zero.empty:
                delta_zero = float(base["total_return"].iloc[0] - zero["total_return"].iloc[0])
                helps_or_hurts = "helps" if delta_zero > 0.0 else "hurts"
                lines.append(
                    f"- `{config_name}`: funding `{helps_or_hurts}` relative to a zero-funding assumption by `{abs(delta_zero):.2%}` of total return."
                )
            if not base.empty and not doubled.empty:
                delta_double = float(doubled["total_return"].iloc[0] - base["total_return"].iloc[0])
                lines.append(
                    f"- `{config_name}` sensitivity from 1.0x to 2.0x funding multiplier: `{delta_double:.2%}` total return delta."
                )
    lines.extend(
        [
            "",
            "Funding multiplier changes only funding cash flows. Signals, regime state, breakout timing and stop logic stay unchanged.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def _ablation_summary_lines(summary: pd.DataFrame) -> list[str]:
    lines = [
        "# Defensive Component Ablation",
        "",
    ]
    if summary.empty or "scenario_name" not in summary.columns:
        lines.append("No ablation rows were produced.")
        lines.extend(["", "## Mark Price Limitation", "", MARK_PRICE_WARNING])
        return lines

    scenario_rows = summary.copy()
    if "period_name" in scenario_rows.columns:
        scenario_rows = scenario_rows[scenario_rows["period_name"] == "full_sample"]
    scenario_rows = scenario_rows.drop_duplicates(subset=["scenario_name"], keep="last")
    if scenario_rows.empty:
        lines.append("No full-sample ablation rows were found.")
        lines.extend(["", "## Mark Price Limitation", "", MARK_PRICE_WARNING])
        return lines

    baseline_row = scenario_rows[scenario_rows["scenario_name"] == "baseline"]
    if baseline_row.empty:
        lines.append("Baseline scenario is missing, so interpretation is limited.")
        lines.extend(["", "## Mark Price Limitation", "", MARK_PRICE_WARNING])
        return lines
    baseline_row = baseline_row.iloc[0]
    compare = scenario_rows.copy()
    compare["delta_return"] = compare["total_return"] - float(baseline_row["total_return"])
    compare["delta_sharpe"] = compare["sharpe"] - float(baseline_row["sharpe"])
    compare["delta_maxdd"] = compare["max_drawdown"] - float(baseline_row["max_drawdown"])
    compare["delta_avg_trade"] = compare["avg_trade"] - float(baseline_row["avg_trade"])

    main_improver = compare[compare["scenario_name"] != "baseline"].sort_values("delta_sharpe", ascending=False).iloc[0]
    trend_cut_candidate = compare[compare["scenario_name"] != "baseline"].sort_values("delta_avg_trade").iloc[0]
    cost_sensitive_candidate = compare[compare["scenario_name"] != "baseline"].assign(
        fee_burden=lambda df: df["fees_total"] / df["trades"].clip(lower=1.0)
    ).sort_values("fee_burden", ascending=False).iloc[0]
    full_combo_row = compare[compare["scenario_name"] == "full_defensive_combo"]
    if not full_combo_row.empty:
        full_combo_row = full_combo_row.iloc[0]
        keep_full_combo = (
            full_combo_row["delta_sharpe"] > 0.0
            and full_combo_row["delta_maxdd"] >= 0.0
            and full_combo_row["delta_return"] >= -0.05
        )
        recommendation = (
            "Keep full combo as default candidate; individual overlays can remain diagnostic."
            if keep_full_combo
            else "Prefer a smaller overlay subset; full combo does not dominate baseline consistently."
        )
    else:
        recommendation = "Full combo scenario missing; cannot issue full-combo recommendation."

    lines.extend(
        [
            f"- Main improvement driver by Sharpe delta: `{main_improver['scenario_name']}` (Sharpe delta `{main_improver['delta_sharpe']:.3f}`).",
            f"- Strongest winner-truncation proxy (avg trade deterioration): `{trend_cut_candidate['scenario_name']}` (avg trade delta `{trend_cut_candidate['delta_avg_trade']:.2f}`).",
            f"- Highest cost-sensitivity proxy (fees per trade): `{cost_sensitive_candidate['scenario_name']}`.",
            recommendation,
            "",
            "Execution-stress impact is approximated here via trade frequency and fee burden. Confirm final decision against dedicated execution stress matrices.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def _mark_replay_comparison_lines(summary: pd.DataFrame) -> list[str]:
    lines = [
        "# Mark Replay Comparison",
        "",
    ]
    if summary.empty:
        lines.append("No rows were produced.")
        lines.extend(["", "## Mark Price Limitation", "", MARK_PRICE_WARNING])
        return lines
    pivot = summary.pivot_table(index="period_name", columns="scenario_name", values="total_return", aggfunc="first")
    stop_pivot = summary.pivot_table(index="period_name", columns="scenario_name", values="stop_exits", aggfunc="first")
    for period in pivot.index:
        last_return = pivot.loc[period].get("baseline_last_replay")
        mark_return = pivot.loc[period].get("baseline_mark_stop_replay")
        if pd.notna(last_return) and pd.notna(mark_return):
            lines.append(
                f"- `{period}` return delta (mark - last): `{float(mark_return - last_return):.2%}`."
            )
        if period in stop_pivot.index:
            last_stops = stop_pivot.loc[period].get("baseline_last_replay")
            mark_stops = stop_pivot.loc[period].get("baseline_mark_stop_replay")
            if pd.notna(last_stops) and pd.notna(mark_stops):
                lines.append(
                    f"  stop exits changed from `{int(last_stops)}` to `{int(mark_stops)}`."
                )
    lines.extend(
        [
            "",
            "This comparison keeps alpha generation unchanged and only switches stop/liquidation trigger source from last to mark.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def _mark_replay_strict_comparison_lines(summary: pd.DataFrame) -> list[str]:
    lines = [
        "# Strict Mark Replay Comparison",
        "",
    ]
    if summary.empty:
        lines.append("No rows were produced.")
        lines.extend(["", "## Mark Price Limitation", "", MARK_PRICE_WARNING])
        return lines

    index = summary.set_index("scenario_name")
    last = index.loc["last_replay_same_strict_period"] if "last_replay_same_strict_period" in index.index else None
    strict_auto = index.loc["mark_replay_strict_auto"] if "mark_replay_strict_auto" in index.index else None
    strict_explicit = index.loc["mark_replay_strict_explicit"] if "mark_replay_strict_explicit" in index.index else None

    if last is not None and strict_auto is not None:
        lines.append(
            f"- Strict period return delta (mark auto - last): `{float(strict_auto['total_return'] - last['total_return']):.2%}`."
        )
        lines.append(
            f"  stop exits changed from `{int(last['stop_exits'])}` to `{int(strict_auto['stop_exits'])}`."
        )

    if strict_auto is not None and strict_explicit is not None:
        starts_match = str(strict_auto.get("effective_start")) == str(strict_explicit.get("effective_start"))
        fallback_match = float(strict_auto.get("mark_fallback_bars", 0.0)) == float(strict_explicit.get("mark_fallback_bars", 0.0))
        lines.append(
            f"- strict_auto vs strict_explicit effective_start match: `{starts_match}`."
        )
        lines.append(
            f"- strict_auto vs strict_explicit fallback bars match: `{fallback_match}`."
        )

    lines.extend(
        [
            "",
            "Strict rerun should be used as the decision-grade reference when fallback bars are non-zero in full-sample mark replay.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def _stop_execution_stress_lines(summary: pd.DataFrame) -> list[str]:
    lines = [
        "# Stop Execution Stress",
        "",
    ]
    if summary.empty:
        lines.append("No rows were produced.")
        lines.extend(["", "## Mark Price Limitation", "", MARK_PRICE_WARNING])
        return lines

    if "execution.stop_extra_slippage_bps" in summary.columns:
        ordered = summary.sort_values("execution.stop_extra_slippage_bps")
        baseline = ordered[ordered["scenario_name"] == "mark_stop_replay"]
        stressed = ordered[ordered["scenario_name"].str.contains("mark_stop_extra_slippage", na=False)]
        if not baseline.empty and not stressed.empty:
            base_return = float(baseline["total_return"].iloc[0])
            worst = stressed.iloc[-1]
            lines.append(
                f"- Mark stop replay total return at extra stop slippage 0 bps: `{base_return:.2%}`."
            )
            lines.append(
                f"- At extra stop slippage `{float(worst['execution.stop_extra_slippage_bps']):.1f}` bps: `{float(worst['total_return']):.2%}`."
            )
            lines.append(
                f"- Delta from baseline mark-stop replay: `{float(worst['total_return'] - base_return):.2%}`."
            )
    lines.extend(
        [
            "",
            "Only stop exits receive extra slippage in this stress. Entries and non-stop exits keep the base execution slippage.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def _build_summary_lines(validation_path: Path, summary: pd.DataFrame, validation_payload: dict[str, Any]) -> list[str]:
    stem = validation_path.stem
    if "mark_replay_strict_comparison" in stem:
        return _mark_replay_strict_comparison_lines(summary)
    if "stop_execution_stress" in stem:
        return _stop_execution_stress_lines(summary)
    if "mark_replay_comparison" in stem:
        return _mark_replay_comparison_lines(summary)
    if "post_2022_holdout" in stem:
        return _holdout_summary_lines(summary)
    if "execution_stress" in stem:
        return _execution_stress_summary_lines(summary)
    if "funding_stress" in stem:
        return _funding_stress_summary_lines(summary)
    if "defensive_ablation" in stem:
        return _ablation_summary_lines(summary)
    return _generic_summary_lines(summary, validation_payload)


def run_validation(validation_path: Path) -> Path:
    with validation_path.open("r", encoding="utf-8") as handle:
        validation_payload = yaml.safe_load(handle)

    periods = normalize_periods(validation_payload)
    scenarios = build_scenarios(validation_payload)
    config_paths = [Path(scenario["config_path"]) for scenario in scenarios if scenario.get("config_path")]
    cache = _load_data_cache(config_paths)

    validation_root = create_run_dir(
        validation_payload.get("run_name", f"validation_{validation_path.stem}"),
        root="runs",
    )

    summary_rows: list[dict[str, Any]] = []
    for period in periods:
        period_name = period["name"]
        period_start = period.get("start")
        period_end = period.get("end")

        for scenario in scenarios:
            scenario_name = scenario["name"]
            config_name = scenario.get("config_name", scenario_name)
            config_path = Path(scenario["config_path"])
            base_payload, bars, funding, mark_bars = cache[str(config_path)]
            period_bars = slice_dataframe(
                bars,
                time_column="open_time",
                start=period_start,
                end=period_end,
                end_inclusive=True,
            )
            period_funding = slice_dataframe(
                funding,
                time_column="funding_time",
                start=period_start,
                end=period_end,
                end_inclusive=True,
            )
            period_mark_bars = None
            if mark_bars is not None:
                period_mark_bars = slice_dataframe(
                    mark_bars,
                    time_column="open_time",
                    start=period_start,
                    end=period_end,
                    end_inclusive=True,
                )
            if period_bars.empty:
                raise ValueError(f"Validation period {period_name} produced no bars for {config_path}")

            overrides = scenario.get("overrides", {})
            payload = apply_overrides(base_payload, overrides)
            payload["report"]["run_name"] = (
                f"{validation_payload.get('artifact_prefix', 'validation')}_"
                f"{slugify(period_name)}_{slugify(scenario_name)}"
            )
            if period_start is not None:
                payload["start"] = period_start
            if period_end is not None:
                payload["end"] = period_end
            result, run_dir = execute_backtest_from_frames(
                config_payload=payload,
                bars=period_bars,
                funding=period_funding,
                mark_bars=period_mark_bars,
                run_root=str(validation_root),
            )
            stop_exits = 0
            if not result.trades.empty and "exit_reason" in result.trades.columns:
                stop_exits = int(result.trades["exit_reason"].fillna("").str.contains("stop", case=False).sum())
            _, liquidation_summary, _ = build_liquidation_safety_report(
                trades=result.trades,
                signals=result.signals,
            )
            summary_row: dict[str, Any] = {
                "period_name": period_name,
                "scenario_name": scenario_name,
                "config_name": config_name,
                "config_path": str(config_path),
                "start": period_start,
                "end": period_end,
                "run_dir": str(run_dir),
            }
            summary_row.update(overrides)
            summary_row.update(result.metrics)
            summary_row["stop_exits"] = stop_exits
            summary_row["liquidation_touches_approx"] = liquidation_summary.get("trades_that_would_touch_liquidation_approx")
            summary_row["avg_trade"] = float(result.trades["net_pnl"].mean()) if not result.trades.empty else pd.NA
            summary_row["median_trade"] = float(result.trades["net_pnl"].median()) if not result.trades.empty else pd.NA
            yearly = compute_yearly_diagnostics(result.equity_curve)
            summary_row.update(yearly)
            summary_rows.append(summary_row)

    summary = metrics_frame(summary_rows)
    summary = sort_summary_frame(summary, validation_payload.get("sort_by"))
    summary.to_csv(validation_root / "summary.csv", index=False)
    alias_path = _write_summary_alias(
        validation_root,
        validation_path,
        summary,
        export_summary_filename=validation_payload.get("export_summary_filename"),
    )

    scenario_summary = aggregate_validation_summary(summary, "scenario_name")
    period_summary = aggregate_validation_summary(summary, "period_name")
    config_summary = aggregate_validation_summary(summary, "config_name")
    scenario_summary.to_csv(validation_root / "scenario_summary.csv", index=False)
    period_summary.to_csv(validation_root / "period_summary.csv", index=False)
    config_summary.to_csv(validation_root / "config_summary.csv", index=False)

    _save_execution_heatmaps(summary, validation_root)
    write_markdown(validation_root / "summary.md", _build_summary_lines(validation_path, summary, validation_payload))

    with (validation_root / "config.snapshot.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(validation_payload, handle, sort_keys=False)

    with (validation_root / "meta.json").open("w", encoding="utf-8") as handle:
        json.dump(
            {
                "runs": len(summary_rows),
                "periods": len(periods),
                "scenarios": len(scenarios),
                "summary_alias": str(alias_path),
            },
            handle,
            indent=2,
            sort_keys=True,
        )

    return validation_root / "summary.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run robustness validation scenarios")
    parser.add_argument("--config", default="configs/validation/btc_robustness.yaml")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    summary_path = run_validation(Path(args.config))
    print(f"Validation summary saved to {summary_path}")


if __name__ == "__main__":
    main()
