from typing import List
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from src.p03_etl_pipeline import query_sqlite_table
from src.schemas import LabourClusterRecord


def run_labour_market_clustering() -> List[LabourClusterRecord]:
    df = query_sqlite_table("table_3_19_3_22_labour")

    # Exclude total manufacturing aggregate row so subsectors & major sectors are clustered cleanly
    df_clean = df[df["sector"] != "Manufacturing (Total)"].copy().reset_index(drop=True)

    df_clean["emp_growth_pct"] = (
        (df_clean["emp_2026"] - df_clean["emp_2022"]) / df_clean["emp_2022"] * 100.0
    ).round(2)
    df_clean["vac_to_place_ratio"] = (
        df_clean["vac_2026"] / df_clean["placements_2026"].clip(lower=0.1)
    ).round(2)
    df_clean["unfilled_rate_pct"] = (
        (df_clean["vac_2026"] - df_clean["placements_2026"]).clip(lower=0.0)
        / df_clean["vac_2026"].clip(lower=0.1)
        * 100.0
    ).round(1)

    features = df_clean[["emp_growth_pct", "vac_to_place_ratio", "prod_growth_2026"]].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(features)

    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    raw_labels = kmeans.fit_predict(X_scaled)

    records: List[LabourClusterRecord] = []
    for idx, row in df_clean.iterrows():
        v_ratio = float(row["vac_to_place_ratio"])
        emp_g = float(row["emp_growth_pct"])
        prod_g = float(row["prod_growth_2026"])
        unfilled = float(row["unfilled_rate_pct"])

        skills_gap_idx = round(
            0.50 * min(v_ratio * 10.0, 100.0)
            + 0.30 * unfilled
            + 0.20 * max(emp_g, 0.0),
            2,
        )

        if v_ratio >= 4.5 and prod_g >= 4.0:
            label = "Cluster A: High-Growth Acute Skills Gap (HGHV / Industrial)"
        elif v_ratio >= 10.0 and prod_g < 0:
            label = "Cluster B: Structural Labour Shortage (Primary / Plantation)"
        else:
            label = "Cluster C: High-Absorption / Balanced Matching (Services)"

        records.append(
            LabourClusterRecord(
                sector=str(row["sector"]),
                employment_2026_k=float(row["emp_2026"]),
                employment_growth_pct=emp_g,
                vacancies_2026_k=float(row["vac_2026"]),
                jobs_created_2026_k=float(row["jobs_created_2026"]),
                placements_2026_k=float(row["placements_2026"]),
                vacancy_to_placement_ratio=v_ratio,
                skills_gap_index=skills_gap_idx,
                cluster_label=label,
            )
        )

    records.sort(key=lambda r: r.skills_gap_index, reverse=True)
    return records
