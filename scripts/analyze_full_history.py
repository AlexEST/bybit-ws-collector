"""Descriptive analytics on BTC+ETH risk-reduced Donchian-4h over full history (2020-04 -> 2026-05).

NOT a new gate-test. Purely descriptive: how does the combined portfolio behave through
different regimes? Yearly breakdown, drawdown distribution, daily-DD frequency vs HT/CFT
limits, equity + drawdown plot.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

INITIAL_BALANCE = 5000.0


def load_equity(run_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(run_dir / "equity_curve.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, format="mixed")
    return df.sort_values("timestamp").reset_index(drop=True)


def load_trades(run_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(run_dir / "trades.csv")
    if not df.empty:
        for col in ("entry_time", "exit_time"):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], utc=True, format="mixed", errors="coerce")
    return df


def combine_equity(btc: pd.DataFrame, eth: pd.DataFrame) -> pd.DataFrame:
    b = btc[["timestamp", "equity"]].rename(columns={"equity": "btc_equity"})
    e = eth[["timestamp", "equity"]].rename(columns={"equity": "eth_equity"})
    merged = pd.merge_asof(b.sort_values("timestamp"), e.sort_values("timestamp"), on="timestamp", direction="backward")
    merged["eth_equity"] = merged["eth_equity"].fillna(INITIAL_BALANCE)
    merged["combined_equity"] = merged["btc_equity"] + merged["eth_equity"] - INITIAL_BALANCE
    return merged


def yearly_breakdown(combined: pd.DataFrame, btc_trades: pd.DataFrame, eth_trades: pd.DataFrame) -> pd.DataFrame:
    df = combined.copy()
    df["year"] = df["timestamp"].dt.year
    rows = []
    for year, grp in df.groupby("year"):
        start_eq = float(grp["combined_equity"].iloc[0])
        end_eq = float(grp["combined_equity"].iloc[-1])
        year_return = (end_eq - start_eq) / start_eq
        running_max = grp["combined_equity"].cummax()
        dd = grp["combined_equity"] / running_max - 1.0
        max_dd = float(dd.min())
        max_dd_ts = grp.loc[dd.idxmin(), "timestamp"]
        all_trades = pd.concat([btc_trades, eth_trades], ignore_index=True)
        if "exit_time" in all_trades.columns:
            year_trades = all_trades[all_trades["exit_time"].dt.year == year]
            n_trades = int(len(year_trades))
            if "net_pnl" in year_trades.columns and not year_trades.empty:
                pos = year_trades.loc[year_trades["net_pnl"] > 0, "net_pnl"].sum()
                neg = year_trades.loc[year_trades["net_pnl"] < 0, "net_pnl"].sum()
                pf = float(pos / abs(neg)) if neg != 0 else float("inf")
                win_rate = float((year_trades["net_pnl"] > 0).mean())
            else:
                pf = 0.0
                win_rate = 0.0
        else:
            n_trades = 0
            pf = 0.0
            win_rate = 0.0
        rows.append({
            "year": int(year),
            "start_equity": round(start_eq, 2),
            "end_equity": round(end_eq, 2),
            "return_pct": round(year_return * 100, 2),
            "max_dd_pct": round(max_dd * 100, 2),
            "max_dd_date": max_dd_ts.strftime("%Y-%m-%d"),
            "n_trades": n_trades,
            "win_rate_pct": round(win_rate * 100, 2),
            "profit_factor": round(pf, 3),
        })
    return pd.DataFrame(rows)


def daily_dd_distribution(combined: pd.DataFrame) -> dict:
    df = combined.copy()
    df["day"] = df["timestamp"].dt.floor("D")
    per_day = df.groupby("day").agg(
        day_open=("combined_equity", "first"),
        day_low=("combined_equity", "min"),
        day_close=("combined_equity", "last"),
    ).reset_index()
    per_day["intraday_dd_usdt"] = per_day["day_open"] - per_day["day_low"]
    per_day["intraday_dd_pct"] = per_day["intraday_dd_usdt"] / per_day["day_open"] * 100
    n = len(per_day)
    return {
        "n_days": n,
        "days_intraday_dd_over_1pct": int((per_day["intraday_dd_pct"] >= 1.0).sum()),
        "days_intraday_dd_over_2pct": int((per_day["intraday_dd_pct"] >= 2.0).sum()),
        "days_intraday_dd_over_3pct": int((per_day["intraday_dd_pct"] >= 3.0).sum()),
        "days_intraday_dd_over_4pct_HT_limit": int((per_day["intraday_dd_pct"] >= 4.0).sum()),
        "days_intraday_dd_over_5pct_HT_breach": int((per_day["intraday_dd_pct"] >= 5.0).sum()),
        "max_intraday_dd_pct": round(float(per_day["intraday_dd_pct"].max()), 3),
        "max_intraday_dd_date": per_day.loc[per_day["intraday_dd_pct"].idxmax(), "day"].strftime("%Y-%m-%d"),
    }


def overall_stats(combined: pd.DataFrame, btc_trades: pd.DataFrame, eth_trades: pd.DataFrame) -> dict:
    df = combined.copy()
    start_eq = float(df["combined_equity"].iloc[0])
    end_eq = float(df["combined_equity"].iloc[-1])
    total_return = (end_eq - start_eq) / start_eq
    duration_years = (df["timestamp"].iloc[-1] - df["timestamp"].iloc[0]).total_seconds() / (365.25 * 86400)
    cagr = (end_eq / start_eq) ** (1.0 / duration_years) - 1.0 if duration_years > 0 else 0.0
    daily = df.set_index("timestamp")["combined_equity"].resample("1D").last().dropna()
    daily_ret = daily.pct_change().dropna()
    sharpe = float(daily_ret.mean() / daily_ret.std() * (365 ** 0.5)) if daily_ret.std() > 0 else 0.0
    running_max = df["combined_equity"].cummax()
    dd = df["combined_equity"] / running_max - 1.0
    max_dd = float(dd.min())
    max_dd_ts = df.loc[dd.idxmin(), "timestamp"]
    underwater = (df["combined_equity"] < running_max).astype(int)
    underwater_runs = (underwater.diff().fillna(0) != 0).cumsum()
    longest_underwater = int(underwater[underwater == 1].groupby(underwater_runs[underwater == 1]).size().max() or 0)
    longest_underwater_days = longest_underwater * 4 / 24

    all_trades = pd.concat([btc_trades, eth_trades], ignore_index=True)
    n_trades = int(len(all_trades))
    if "net_pnl" in all_trades.columns and not all_trades.empty:
        pos = all_trades.loc[all_trades["net_pnl"] > 0, "net_pnl"].sum()
        neg = all_trades.loc[all_trades["net_pnl"] < 0, "net_pnl"].sum()
        pf = float(pos / abs(neg)) if neg != 0 else float("inf")
        win_rate = float((all_trades["net_pnl"] > 0).mean())
    else:
        pf = 0.0
        win_rate = 0.0

    return {
        "duration_years": round(duration_years, 2),
        "start_date": str(df["timestamp"].iloc[0]),
        "end_date": str(df["timestamp"].iloc[-1]),
        "start_equity": round(start_eq, 2),
        "end_equity": round(end_eq, 2),
        "total_return_pct": round(total_return * 100, 2),
        "cagr_pct": round(cagr * 100, 2),
        "sharpe_annualized": round(sharpe, 3),
        "max_drawdown_pct": round(max_dd * 100, 2),
        "max_drawdown_date": max_dd_ts.strftime("%Y-%m-%d"),
        "longest_underwater_days_approx": round(longest_underwater_days, 1),
        "n_trades_total": n_trades,
        "n_btc_trades": int(len(btc_trades)),
        "n_eth_trades": int(len(eth_trades)),
        "win_rate_pct": round(win_rate * 100, 2),
        "profit_factor": round(pf, 3),
    }


def plot_equity_and_dd(combined: pd.DataFrame, output_dir: Path) -> None:
    df = combined.copy()
    fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
    axes[0].plot(df["timestamp"], df["combined_equity"], label="Combined", color="black", linewidth=1.5)
    axes[0].plot(df["timestamp"], df["btc_equity"], label="BTC alone", color="orange", alpha=0.5)
    axes[0].plot(df["timestamp"], df["eth_equity"], label="ETH alone", color="blue", alpha=0.5)
    axes[0].axhline(INITIAL_BALANCE, color="gray", linestyle="--", alpha=0.5)
    axes[0].set_ylabel("Equity (USDT)")
    axes[0].set_title("BTC+ETH Risk-Reduced Donchian-4h, full history (sizing 0.20 each, 10 bps)")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    running_max = df["combined_equity"].cummax()
    dd = (df["combined_equity"] / running_max - 1.0) * 100
    axes[1].fill_between(df["timestamp"], dd, 0, color="red", alpha=0.3)
    axes[1].plot(df["timestamp"], dd, color="darkred", linewidth=1)
    axes[1].axhline(-10.0, color="red", linestyle="--", alpha=0.5, label="HT/CFT max-loss limit (-10%)")
    axes[1].set_ylabel("Drawdown (%)")
    axes[1].set_xlabel("Date")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(output_dir / "full_history_equity_drawdown.png", dpi=120)
    plt.close(fig)


def write_report(
    overall: dict,
    yearly: pd.DataFrame,
    daily_dd: dict,
    output_dir: Path,
) -> None:
    lines = [
        "# BTC+ETH Risk-Reduced Donchian-4h — Full-History Descriptive Analytics",
        "",
        "**This is descriptive analytics, NOT a new gate-test.** Same strategy as the prior pre-registered HyroTrader/CFT tests (sizing 0.20 each, per-trade risk 1.5%, mandatory stop, 10 bps slippage), now run over the FULL history 2020-04 to 2026-05. Includes the IS data the strategy was originally developed on. Use to understand how the strategy behaves through different market regimes; do NOT interpret these numbers as fresh validation.",
        "",
        "## Overall stats",
        "",
        f"- Period: {overall['start_date']} → {overall['end_date']} ({overall['duration_years']} years)",
        f"- Initial: {overall['start_equity']:.2f} USDT, Final: {overall['end_equity']:.2f} USDT",
        f"- **Total return: {overall['total_return_pct']:+.2f}%**",
        f"- **CAGR: {overall['cagr_pct']:+.2f}%**",
        f"- **Sharpe (annualized): {overall['sharpe_annualized']}**",
        f"- **Max drawdown: {overall['max_drawdown_pct']:.2f}%** on {overall['max_drawdown_date']}",
        f"- Longest underwater stretch: ~{overall['longest_underwater_days_approx']} days",
        f"- Total trades: {overall['n_trades_total']} (BTC: {overall['n_btc_trades']}, ETH: {overall['n_eth_trades']})",
        f"- Win rate: {overall['win_rate_pct']:.2f}%",
        f"- Profit factor: {overall['profit_factor']}",
        "",
        "## Year-by-year breakdown",
        "",
        "| Year | Start eq | End eq | Return | Max DD | DD date | Trades | Win % | PF |",
        "|---|---:|---:|---:|---:|---|---:|---:|---:|",
    ]
    for _, row in yearly.iterrows():
        lines.append(
            f"| {row['year']} | {row['start_equity']:.2f} | {row['end_equity']:.2f} | "
            f"{row['return_pct']:+.2f}% | {row['max_dd_pct']:.2f}% | {row['max_dd_date']} | "
            f"{row['n_trades']} | {row['win_rate_pct']:.1f}% | {row['profit_factor']} |"
        )
    lines.extend(
        [
            "",
            "## Daily-DD distribution (intraday peak→trough on combined equity)",
            "",
            f"- Total days analyzed: {daily_dd['n_days']}",
            f"- Days with intraday DD ≥ 1%: {daily_dd['days_intraday_dd_over_1pct']} ({daily_dd['days_intraday_dd_over_1pct']/daily_dd['n_days']*100:.2f}%)",
            f"- Days with intraday DD ≥ 2%: {daily_dd['days_intraday_dd_over_2pct']} ({daily_dd['days_intraday_dd_over_2pct']/daily_dd['n_days']*100:.2f}%)",
            f"- Days with intraday DD ≥ 3%: {daily_dd['days_intraday_dd_over_3pct']} ({daily_dd['days_intraday_dd_over_3pct']/daily_dd['n_days']*100:.2f}%)",
            f"- **Days with intraday DD ≥ 4% (HT/CFT internal buffer): {daily_dd['days_intraday_dd_over_4pct_HT_limit']}**",
            f"- **Days with intraday DD ≥ 5% (actual HT/CFT breach): {daily_dd['days_intraday_dd_over_5pct_HT_breach']}**",
            f"- Worst observed intraday DD: {daily_dd['max_intraday_dd_pct']:.2f}% on {daily_dd['max_intraday_dd_date']}",
            "",
            "## Equity + drawdown plot",
            "",
            "![equity](full_history_equity_drawdown.png)",
            "",
            "## Caveats — why this is NOT a new validation",
            "",
            "- These numbers INCLUDE 2020-2024 IS data on which the Donchian baseline was originally tuned. Full-history Sharpe/return/PF are NOT independent validation.",
            "- Active enforcement of HT/CFT daily-DD breaker is NOT modeled here. The numbers reflect free-running equity. If the breaker had fired (rows above with intraday DD ≥ 4-5%), the actual realized P&L would differ.",
            "- The OOS 2025+2026 numbers from the pre-registered tests stand independent of this descriptive view. Those gates are the actual validation layer; this report is just for understanding regime behavior.",
            "",
            "## How to read year-by-year",
            "",
            "Use the yearly table to see how the strategy behaves in different regimes (2021 bull, 2022 bear, 2023 chop, 2024 bull, 2025 sideways/correction). A strategy that's robust should show positive PF across most regimes. A strategy that depends on one specific regime will show that pattern starkly.",
        ]
    )
    (output_dir / "full_history_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    import sys
    btc_pattern = sys.argv[1] if len(sys.argv) > 1 else "*btc_donchian_riskreduced_full"
    eth_pattern = sys.argv[2] if len(sys.argv) > 2 else "*eth_donchian_riskreduced_full"
    output_root = sys.argv[3] if len(sys.argv) > 3 else "runs/full_history_analytics"
    btc_run = sorted(Path("runs").glob(btc_pattern))[-1]
    eth_run = sorted(Path("runs").glob(eth_pattern))[-1]
    print(f"BTC run: {btc_run}")
    print(f"ETH run: {eth_run}")

    btc_eq = load_equity(btc_run)
    eth_eq = load_equity(eth_run)
    btc_t = load_trades(btc_run)
    eth_t = load_trades(eth_run)

    combined = combine_equity(btc_eq, eth_eq)
    output_dir = Path(output_root)
    output_dir.mkdir(parents=True, exist_ok=True)
    combined.to_csv(output_dir / "combined_equity.csv", index=False)

    overall = overall_stats(combined, btc_t, eth_t)
    yearly = yearly_breakdown(combined, btc_t, eth_t)
    daily_dd = daily_dd_distribution(combined)

    yearly.to_csv(output_dir / "yearly_breakdown.csv", index=False)
    with (output_dir / "overall_stats.json").open("w", encoding="utf-8") as h:
        json.dump(overall, h, indent=2, default=str)
    with (output_dir / "daily_dd_distribution.json").open("w", encoding="utf-8") as h:
        json.dump(daily_dd, h, indent=2, default=str)

    plot_equity_and_dd(combined, output_dir)
    write_report(overall, yearly, daily_dd, output_dir)
    print(f"Report: {output_dir / 'full_history_report.md'}")
    print(f"Total return: {overall['total_return_pct']:+.2f}%, CAGR: {overall['cagr_pct']:+.2f}%, Sharpe: {overall['sharpe_annualized']}, Max DD: {overall['max_drawdown_pct']:.2f}%")


if __name__ == "__main__":
    main()
