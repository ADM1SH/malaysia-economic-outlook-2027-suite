from typing import Dict, List
import pandas as pd

from src.p03_etl_pipeline import query_sqlite_table
from src.schemas import InflationPassThroughResult


def simulate_oil_and_subsidy_pass_through(
    brent_shock_usd: float = 20.0,
    subsidy_retention_pct: float = 100.0,
) -> InflationPassThroughResult:
    # Empirical parameters from Feature Article 1.2 (Report pp. 34-37 / PDF pp. 56-59):
    # +USD20 Brent shock -> +0.74 ppt PPI and +0.14 ppt CPI under full RON95 RM1.99 stabilisation (RM40B fiscal cost)
    scale = brent_shock_usd / 20.0
    ppi_short_run = round(0.74 * scale, 3)

    # If subsidy retention drops below 100%, unbuffered PPI-to-CPI pass-through rises from 20% toward 40%
    unbuffered_share = max(0.0, (100.0 - subsidy_retention_pct) / 100.0)
    effective_pass_ratio = 0.189 + (0.211 * unbuffered_share)
    cpi_short_run = round(ppi_short_run * effective_pass_ratio, 3)

    long_run_pass_pct = round(40.0 + (25.0 * unbuffered_share), 1)
    fiscal_cost_rm_bil = round(40.0 * (subsidy_retention_pct / 100.0) * max(0.5, scale), 2)

    return InflationPassThroughResult(
        brent_shock_usd=brent_shock_usd,
        short_run_ppi_impact_ppt=ppi_short_run,
        short_run_cpi_impact_ppt=cpi_short_run,
        long_run_pass_through_pct=long_run_pass_pct,
        subsidy_fiscal_cost_rm_bil=fiscal_cost_rm_bil,
    )


def get_24_month_impulse_response(brent_shock_usd: float = 20.0) -> pd.DataFrame:
    # Feature Article 1.2 Figure 1.2.3: Cost pass-through curve over 24 months
    base_curve = [
        4.5, 8.2, 20.4, 23.8, 25.2, 26.8, 27.9, 28.8, 29.8, 30.8, 31.8, 32.8,
        33.9, 34.4, 34.9, 35.6, 36.1, 36.6, 37.0, 37.4, 37.9, 38.3, 38.8, 39.2,
    ]
    scale = brent_shock_usd / 20.0
    rows: List[Dict[str, float]] = []
    for m_idx, pct_val in enumerate(base_curve, start=1):
        rows.append(
            {
                "month": float(m_idx),
                "pass_through_pct": round(pct_val, 2),
                "cumulative_cpi_impact_ppt": round(0.74 * scale * (pct_val / 100.0), 3),
            }
        )
    return pd.DataFrame(rows)


def get_ppi_cpi_stage_comparison() -> pd.DataFrame:
    return query_sqlite_table("table_3_14_3_18_inflation_series")
