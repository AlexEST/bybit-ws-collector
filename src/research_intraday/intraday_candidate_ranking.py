from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def _score(row: pd.Series) -> float:
    total = 0.0
    target_reached = bool(row.get("target_reached", False))
    if target_reached:
        total += 50.0
        days = row.get("days_to_reach_10pct_profit_target")
        if pd.notna(days):
            total -= float(days) * 0.05
    total += float(row.get("profit_factor", 0.0) or 0.0) * 10.0
    total += float(row.get("sharpe_ratio", 0.0) or 0.0) * 10.0
    total += float(row.get("total_return_pct", 0.0) or 0.0) * 0.5
    total -= abs(float(row.get("max_drawdown_pct", 0.0) or 0.0)) * 2.0
    total -= abs(float(row.get("max_daily_drawdown_pct", 0.0) or 0.0)) * 3.0
    total -= float(row.get("daily_dd_stop_count", 0.0) or 0.0) * 20.0
    total -= (100.0 if bool(row.get("total_dd_stop_triggered", False)) else 0.0)
    return total


def _is_rejected(row: pd.Series) -> tuple[bool, str]:
    if bool(row.get("total_dd_stop_triggered", False)):
        return True, "total_dd_stop_triggered"
    if float(row.get("daily_dd_stop_count", 0)) > 0:
        return True, "daily_dd_stop_count>0"
    if int(row.get("number_of_trades", 0)) < 30:
        return True, "trades<30"
    if float(row.get("profit_factor", 0.0) or 0.0) < 1.1:
        return True, "profit_factor<1.1"
    if float(row.get("max_drawdown_pct", 0.0) or 0.0) < -8.0:
        return True, "max_drawdown<-8%"
    if float(row.get("max_daily_drawdown_pct", 0.0) or 0.0) < -4.0:
        return True, "max_daily_drawdown<-4%"
    return False, ""


def rank_candidates(sweep_path: Path) -> Path:
    df = pd.read_csv(sweep_path)
    if df.empty:
        raise ValueError("Sweep file is empty")
    ranked = df.copy()
    ranked["score"] = ranked.apply(_score, axis=1)
    ranked["rejected"] = False
    ranked["reject_reason"] = ""

    # Survives 10 bps slippage: same config signature except slippage_bps.
    signature_cols = [col for col in ranked.columns if col not in {"slippage_bps", "total_return_pct", "win_rate_pct", "profit_factor", "max_drawdown_pct", "max_daily_drawdown_pct", "average_rr_achieved", "number_of_trades", "sharpe_ratio", "days_to_reach_10pct_profit_target", "target_reached", "daily_dd_stop_count", "total_dd_stop_triggered", "fees_total", "run_dir", "combo_id", "score", "rejected", "reject_reason"}]
    ranked["signature"] = ranked[signature_cols].astype(str).agg("|".join, axis=1)
    survives_map: dict[str, bool] = {}
    for signature, part in ranked.groupby("signature"):
        s10 = part[part.get("slippage_bps", 0) >= 10.0]
        survives_map[signature] = bool(
            not s10.empty
            and ((s10["profit_factor"] > 1.1) & (s10["daily_dd_stop_count"] == 0) & (s10["total_dd_stop_triggered"] == False)).any()  # noqa: E712
        )
    ranked["survives_10bps_slippage"] = ranked["signature"].map(survives_map).fillna(False)

    rejected_flags = ranked.apply(_is_rejected, axis=1)
    ranked["rejected"] = rejected_flags.apply(lambda item: item[0])
    ranked["reject_reason"] = rejected_flags.apply(lambda item: item[1])
    ranked = ranked.sort_values(["rejected", "score"], ascending=[True, False]).reset_index(drop=True)

    output_dir = sweep_path.parent
    ranked.drop(columns=["signature"], errors="ignore").to_csv(output_dir / "candidate_ranking.csv", index=False)
    lines = [
        "# Intraday Candidate Ranking",
        "",
        f"- Candidates: `{len(ranked)}`",
        f"- Non-rejected: `{int((~ranked['rejected']).sum())}`",
        f"- Rejected: `{int(ranked['rejected'].sum())}`",
        "",
        "Top 10:",
    ]
    for _, row in ranked.head(10).iterrows():
        lines.append(
            f"- `{row['combo_id']}` score `{row['score']:.2f}`, target `{row['target_reached']}`, PF `{row['profit_factor']}`, DD `{row['max_drawdown_pct']}`"
        )
    (output_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    meta = {"sweep": str(sweep_path), "generated_rows": len(ranked)}
    with (output_dir / "candidate_ranking.meta.json").open("w", encoding="utf-8") as handle:
        json.dump(meta, handle, indent=2, sort_keys=True)
    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Rank intraday sweep candidates")
    parser.add_argument("--sweep", required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output = rank_candidates(Path(args.sweep))
    print(f"Candidate ranking saved to {output}")


if __name__ == "__main__":
    main()
