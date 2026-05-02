from __future__ import annotations

import pandas as pd

from src.reports.slippage_breakeven import build_slippage_breakeven


def test_slippage_breakeven_finds_last_positive_slippage() -> None:
    stress = pd.DataFrame(
        {
            "config_name": ["baseline", "baseline", "baseline"],
            "fee_bps": [5.0, 5.0, 5.0],
            "slippage_bps": [0.0, 5.0, 10.0],
            "cagr": [0.2, 0.05, -0.01],
            "sharpe": [1.1, 0.2, -0.1],
            "profit_factor": [1.3, 1.05, 0.9],
            "calmar": [0.7, 0.2, -0.1],
        }
    )

    report = build_slippage_breakeven(stress)
    row = report.iloc[0]
    assert row["max_slippage_bps_with_positive_CAGR"] == 5.0
    assert row["max_slippage_bps_with_positive_Sharpe"] == 5.0
    assert row["max_slippage_bps_with_profit_factor_above_1"] == 5.0
    assert row["max_slippage_bps_with_calmar_above_0"] == 5.0
