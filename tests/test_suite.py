from src.config import CSV_DIR, HYGR_INDEXED_CSV_PATH, SQLITE_DB_PATH
from src.p01_state_cpi import (
    compute_state_cpi_and_rpi,
    get_hygr_regional_pressure_summary,
)
from src.p02_retail_forecaster import (
    HYGR_CHANNELS,
    forecast_hygr_retail_demand,
    get_macro_consumption_drivers_table,
    parse_hygr_sql_upload_counts,
)
from src.p03_etl_pipeline import query_sqlite_table, run_etl_pipeline
from src.p04_report_rag import answer_report_question, build_or_load_rag_corpus
from src.p05_gdp_nowcast import run_gdp_nowcast_model
from src.p06_trade_network import get_sankey_trade_flows, get_trade_partner_summaries
from src.p07_inflation_drivers import (
    get_24_month_impulse_response,
    get_ppi_cpi_stage_comparison,
    simulate_oil_and_subsidy_pass_through,
)
from src.p08_labour_clustering import run_labour_market_clustering
from src.p09_banking_stress import analyze_banking_stress_and_anomalies
from src.p10_sdg_tracker import evaluate_sdg_progress


def test_p03_etl_pipeline_and_sqlite() -> None:
    manifest, refreshed = run_etl_pipeline(force_refresh=True)
    assert refreshed is True
    assert manifest.tables_extracted == 14
    assert manifest.total_rows > 120
    assert SQLITE_DB_PATH.exists()

    for table_name in manifest.table_names:
        assert (CSV_DIR / f"{table_name}.csv").exists()

    df_cpi = query_sqlite_table("table_3_16_state_cpi")
    assert len(df_cpi) == 17
    assert "Pulau Pinang" in df_cpi["state"].values

    manifest2, refreshed2 = run_etl_pipeline(force_refresh=False)
    assert refreshed2 is False
    assert manifest2.pdf_sha256 == manifest.pdf_sha256


def test_p01_state_cpi_and_hygr_rpi() -> None:
    records = compute_state_cpi_and_rpi()
    assert len(records) == 17
    assert all(r.retail_pressure_index > 0 for r in records)

    df_reg = get_hygr_regional_pressure_summary()
    assert set(df_reg["region_group"]) == {"Klang Valley", "Penang", "Sabah", "Sarawak"}


def test_p02_hygr_4_channel_retail_forecaster() -> None:
    counts = parse_hygr_sql_upload_counts()
    assert set(counts.keys()) == set(HYGR_CHANNELS)

    metrics = forecast_hygr_retail_demand(4.8, 2.3, 2.0)
    assert len(metrics) == 40
    assert HYGR_INDEXED_CSV_PATH.exists()
    channels_in_out = {m.platform_region for m in metrics}
    assert channels_in_out == {"Shopee MY", "Shopee SG", "TikTok MY", "TikTok SG"}

    df_drivers = get_macro_consumption_drivers_table()
    assert len(df_drivers) >= 8


def test_p04_report_rag_west_asia_query() -> None:
    corpus = build_or_load_rag_corpus(force_rebuild=False)
    assert len(corpus) >= 240

    response = answer_report_question(
        "What does the report say about manufacturing in West Asia?"
    )
    assert len(response.citations) > 0
    cited_pages = [c.page_number for c in response.citations]
    assert any(p in cited_pages for p in [108, 109, 110, 111, 112])
    assert "Page 108" in response.answer or "Strait of Hormuz" in response.answer


def test_p05_gdp_nowcast_model() -> None:
    results = run_gdp_nowcast_model(services_2027_growth_pct=5.2, ipi_2027_growth_pct=4.3)
    assert len(results) == 6
    res_2027 = [r for r in results if r.year == 2027][0]
    assert 4.2 <= res_2027.nowcast_point_pct <= 5.2
    assert res_2027.within_official_range is True


def test_p06_trade_partner_sankey_and_concentration() -> None:
    summaries, metrics = get_trade_partner_summaries("2026_8m")
    assert len(summaries) == 10
    assert summaries[0].partner == "China"
    assert metrics["hhi_total_trade"] > 1000.0
    assert metrics["gtri_2026_score"] == 66.03

    sankey = get_sankey_trade_flows()
    assert len(sankey["nodes"]) > 10
    assert len(sankey["sources"]) == len(sankey["targets"]) == len(sankey["values"])


def test_p07_inflation_drivers_and_pass_through() -> None:
    sim = simulate_oil_and_subsidy_pass_through(brent_shock_usd=20.0, subsidy_retention_pct=100.0)
    assert sim.short_run_ppi_impact_ppt == 0.74
    assert abs(sim.short_run_cpi_impact_ppt - 0.14) <= 0.01
    assert sim.long_run_pass_through_pct == 40.0

    df_irf = get_24_month_impulse_response(20.0)
    assert len(df_irf) == 24
    df_stage = get_ppi_cpi_stage_comparison()
    assert len(df_stage) == 20


def test_p08_labour_market_clustering() -> None:
    records = run_labour_market_clustering()
    assert len(records) == 11
    assert any("Skills Gap" in r.cluster_label for r in records)
    assert all(r.vacancy_to_placement_ratio > 0 for r in records)


def test_p09_banking_stress_and_anomalies() -> None:
    stress_list, df_yields, kpis = analyze_banking_stress_and_anomalies(z_threshold=1.35)
    assert len(stress_list) == 13
    assert len(df_yields) == 8
    assert any(s.is_anomaly for s in stress_list)
    assert kpis["gross_impaired_loans_ratio_pct"] == 1.4
    assert kpis["aaa_5y_spread_bps"] == 20.0


def test_p10_sdg_progress_tracker() -> None:
    scores, goal_summary, counts = evaluate_sdg_progress()
    assert len(scores) >= 35
    assert len(goal_summary) == 17
    assert counts["Improving"] > 0
    assert counts["Lagging / Regressing"] > 0
