import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import adm_theme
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
from src.p04_report_rag import answer_report_question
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
from src.ui_theme import (
    apply_kit_plotly,
    esc,
    inject_card_css,
    render_empty_state,
    render_error_state,
)

C = adm_theme.C

st.set_page_config(
    page_title="Malaysia Economic Outlook 2027 Suite",
    layout="wide",
    initial_sidebar_state="expanded",
)
adm_theme.apply()
inject_card_css()

PROJECTS = [
    "01. State CPI & Retail Pressure Index (Table 3.16)",
    "02. HYGR 4-Channel Retail Demand Forecaster (Table 3.5)",
    "03. Report-to-Dataset ETL Pipeline (CSV & SQLite)",
    "04. Chat with the 258-Page Report (RAG)",
    "05. GDP Nowcasting Model (Tables 3.1 - 3.3)",
    "06. Trade Partner Sankey & Concentration (Tables 3.7 - 3.12)",
    "07. Inflation Drivers & Pass-Through Lag (Tables 3.14 - 3.18)",
    "08. Labour Market Clustering & Skills Gap (Tables 3.19 - 3.22)",
    "09. Banking Stress & Credit Anomaly Detection (Tables 4.3 - 4.6)",
    "10. SDG Progress Tracker & Lagging Goals (Table 5.1)",
]

with st.sidebar:
    st.markdown("### ECONOMIC OUTLOOK 2027")
    st.caption("Ministry of Finance Malaysia | 10-Project Workbench")
    selected_project = st.radio("SELECT MODULE", PROJECTS, index=0)
    st.markdown("---")
    st.caption("ADM UI Kit v3.1.1 Archive | 4-Channel HYGR Matrix Ready")


def render_p01() -> None:
    st.header("01. State-Level CPI & Retail Pressure Index (Table 3.16)")
    st.write(
        "Cost of living across Malaysian states (2022-2026) with a composite Retail Pressure Index (RPI) "
        "mapped onto HYGR store regions: Klang Valley (Selangor, KL, Putrajaya), Pulau Pinang, Sabah, and Sarawak."
    )
    try:
        records = compute_state_cpi_and_rpi()
        if not records:
            render_empty_state("No state CPI records available.")
            return

        df_all = pd.DataFrame([r.model_dump() for r in records])
        df_hygr_reg = get_hygr_regional_pressure_summary()

        cols = st.columns(4)
        for idx, row in df_hygr_reg.iterrows():
            with cols[idx % 4]:
                st.metric(
                    label=f"{row['region_group']} RPI",
                    value=f"{row['retail_pressure_index']:.2f}",
                    delta=f"2026 CPI: {row['cpi_2026']:.1f}% | Food: {row['food_2026']:.1f}%",
                )

        c1, c2 = st.columns(2)
        with c1:
            df_states = df_all[df_all["state"] != "Malaysia"].sort_values(
                "retail_pressure_index", ascending=True
            )
            fig = go.Figure(
                go.Bar(
                    x=df_states["retail_pressure_index"],
                    y=df_states["state"],
                    orientation="h",
                    marker_color=[
                        C["chart"][3]
                        if rg in ["Klang Valley", "Penang", "Sabah", "Sarawak"]
                        else C["chart"][0]
                        for rg in df_states["region_group"]
                    ],
                )
            )
            st.plotly_chart(
                apply_kit_plotly(
                    fig, "Retail Pressure Index by State (Red = HYGR Core Regions)", 480
                ),
                use_container_width=True,
            )

        with c2:
            fig2 = go.Figure()
            fig2.add_trace(
                go.Bar(
                    name="Headline CPI 2026 (%)",
                    x=df_hygr_reg["region_group"],
                    y=df_hygr_reg["cpi_2026"],
                    marker_color=C["chart"][0],
                )
            )
            fig2.add_trace(
                go.Bar(
                    name="Food & Beverage CPI 2026 (%)",
                    x=df_hygr_reg["region_group"],
                    y=df_hygr_reg["food_2026"],
                    marker_color=C["chart"][1],
                )
            )
            fig2.add_trace(
                go.Bar(
                    name="Retail Pressure Index",
                    x=df_hygr_reg["region_group"],
                    y=df_hygr_reg["retail_pressure_index"],
                    marker_color=C["chart"][3],
                )
            )
            fig2.update_layout(barmode="group")
            st.plotly_chart(
                apply_kit_plotly(fig2, "HYGR Core Store Regions Comparison", 480),
                use_container_width=True,
            )

        st.subheader("HYGR Store Region Summary")
        st.dataframe(df_hygr_reg, use_container_width=True)
        st.subheader("Full State CPI Dataset (Table 3.16)")
        st.dataframe(df_all, use_container_width=True)
    except Exception as exc:
        render_error_state(f"Failed to load State CPI module: {exc}")


def render_p02() -> None:
    st.header("02. HYGR 4-Channel Retail Demand Forecaster (Table 3.5)")
    st.write(
        "Ridge macro-to-micro demand forecaster linking Private Consumption Indicators (Table 3.5), "
        "CPI (Table 3.13), and Employment (Table 3.19) to HYGR sales across Shopee MY, Shopee SG, TikTok MY, and TikTok SG."
    )
    try:
        c_s1, c_s2, c_s3 = st.columns(3)
        with c_s1:
            priv_cons_g = st.slider(
                "2027 Private Consumption Growth (%)", 2.0, 8.0, 4.8, 0.1
            )
        with c_s2:
            cpi_inf = st.slider("2027 Headline CPI Inflation (%)", 1.0, 5.0, 2.3, 0.1)
        with c_s3:
            emp_g = st.slider("2027 Employment Growth (%)", 0.5, 4.0, 2.0, 0.1)

        metrics = forecast_hygr_retail_demand(
            private_consumption_growth_pct=priv_cons_g,
            cpi_inflation_pct=cpi_inf,
            employment_growth_pct=emp_g,
        )
        if not metrics:
            render_empty_state("No HYGR channel metrics returned.")
            return

        df_m = pd.DataFrame([m.model_dump() for m in metrics])
        upload_counts = parse_hygr_sql_upload_counts()

        k_cols = st.columns(4)
        for idx, ch in enumerate(HYGR_CHANNELS):
            ch_df = df_m[df_m["platform_region"] == ch]
            q2_27 = ch_df.iloc[-1]
            with k_cols[idx]:
                st.metric(
                    label=f"{ch} (2027-Q2 Fcst Index)",
                    value=f"{q2_27['macro_predicted_index']:.1f}",
                    delta=f"Avg Basket: RM {q2_27['basket_size_rm']:.2f} | SQL Batches: {upload_counts.get(ch, 0)}",
                )

        fig = go.Figure()
        colors = {
            "Shopee MY": C["chart"][0],
            "Shopee SG": C["chart"][1],
            "TikTok MY": C["chart"][2],
            "TikTok SG": C["chart"][3],
        }
        for ch in HYGR_CHANNELS:
            sub = df_m[df_m["platform_region"] == ch]
            fig.add_trace(
                go.Scatter(
                    x=sub["period"],
                    y=sub["sales_index"],
                    mode="lines+markers",
                    name=f"{ch} Actual/Base",
                    line=dict(color=colors[ch], width=2.5),
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=sub["period"],
                    y=sub["macro_predicted_index"],
                    mode="lines",
                    name=f"{ch} Macro Model",
                    line=dict(color=colors[ch], width=2, dash="dot"),
                )
            )

        st.plotly_chart(
            apply_kit_plotly(
                fig,
                "HYGR 4-Channel Sales Index Trajectory vs Macro Consumption Model (2025-Q1 = 100)",
                460,
            ),
            use_container_width=True,
        )

        st.subheader("Public Macro Consumption Indicators (Table 3.5)")
        st.dataframe(get_macro_consumption_drivers_table(), use_container_width=True)
        st.subheader("HYGR 4-Channel Indexed Matrix (Shopee MY, Shopee SG, TikTok MY, TikTok SG)")
        st.dataframe(df_m, use_container_width=True)
    except Exception as exc:
        render_error_state(f"Failed to run HYGR Retail Forecaster: {exc}")


def render_p03() -> None:
    st.header("03. Report-to-Dataset ETL Pipeline (CSV & SQLite)")
    st.write(
        "Automated extraction of Economic Outlook 2027 statistical tables into normalized CSV files "
        "and a relational SQLite database with SHA-256 content-hash verification."
    )
    try:
        force = st.button("FORCE REBUILD SQLITE & CSV PIPELINE")
        manifest, was_rebuilt = run_etl_pipeline(force_refresh=force)

        c1, c2, c3 = st.columns(3)
        c1.metric("Tables Extracted", str(manifest.tables_extracted))
        c2.metric("Total Canonical Rows", str(manifest.total_rows))
        c3.metric("Pipeline Status", "Rebuilt" if was_rebuilt else "SHA-256 Verified Cache")

        st.markdown(
            f'<div class="adm-card"><strong>PDF SHA-256:</strong> <code>{esc(manifest.pdf_sha256)}</code><br>'
            f'<strong>Edition:</strong> {esc(manifest.release_edition)}<br>'
            f'<strong>Last Extracted:</strong> {esc(manifest.extracted_at_iso)}</div>',
            unsafe_allow_html=True,
        )

        chosen_table = st.selectbox("Inspect SQLite Table", manifest.table_names)
        if chosen_table:
            df_t = query_sqlite_table(chosen_table)
            st.dataframe(df_t, use_container_width=True)
            csv_bytes = df_t.to_csv(index=False).encode("utf-8")
            st.download_button(
                label=f"DOWNLOAD {chosen_table.upper()}.CSV",
                data=csv_bytes,
                file_name=f"{chosen_table}.csv",
                mime="text/csv",
            )
    except Exception as exc:
        render_error_state(f"ETL Pipeline Error: {exc}")


def render_p04() -> None:
    st.header("04. Chat with the 258-Page Report (RAG)")
    st.write(
        "Hybrid TF-IDF / n-gram and Local LLM (LM Studio / Ollama) question-answering engine "
        "across all 258 pages with page-level citations."
    )
    try:
        preset_questions = [
            "What does the report say about manufacturing in West Asia?",
            "How much does a USD20 increase in Brent crude oil affect PPI and CPI?",
            "What is Malaysia's score and rank in the Global Trade Resilience Index 2026?",
            "What is the GDP growth forecast for Malaysia in 2026 and 2027?",
            "What are the targets and achievements of the GEAR-uP programme?",
        ]
        selected_preset = st.selectbox("Sample Questions", preset_questions)
        user_query = st.text_input("Ask any question about Economic Outlook 2027:", value=selected_preset)

        if not user_query.strip():
            render_empty_state("Enter a question above to search all 258 pages.")
            return

        rag_res = answer_report_question(user_query, top_k=4)
        st.markdown(
            f'<div class="adm-card"><strong>Backend Used:</strong> {esc(rag_res.backend_used)}<br><br>'
            f'{esc(rag_res.answer)}</div>',
            unsafe_allow_html=True,
        )

        st.subheader("Retrieved Page Citations")
        if not rag_res.citations:
            render_empty_state("No page citations matched the query.")
        else:
            for cit in rag_res.citations:
                st.markdown(
                    f'<div class="adm-card">'
                    f'<strong>[Page {cit.page_number}] {esc(cit.chapter_title)}</strong> '
                    f'(Relevance Score: {cit.relevance_score:.4f})<br>'
                    f'<span>{esc(cit.text_snippet)}</span></div>',
                    unsafe_allow_html=True,
                )
    except Exception as exc:
        render_error_state(f"RAG Engine Error: {exc}")


def render_p05() -> None:
    st.header("05. GDP Nowcasting Model (Tables 3.1, 3.2, 3.3)")
    st.write(
        "Bridge regression predicting real GDP growth from the Index of Services (Table 3.2) "
        "and Industrial Production Index (Table 3.3), tested against the Government's 4.2% to 5.2% target range for 2027."
    )
    try:
        c1, c2 = st.columns(2)
        with c1:
            srv_in = st.slider("2027 Index of Services Growth (%)", 2.0, 8.0, 5.2, 0.1)
        with c2:
            ipi_in = st.slider("2027 Industrial Production Index Growth (%)", 1.0, 8.0, 4.3, 0.1)

        results = run_gdp_nowcast_model(
            services_2027_growth_pct=srv_in,
            ipi_2027_growth_pct=ipi_in,
        )
        df_res = pd.DataFrame([r.model_dump() for r in results])
        r2027 = results[-1]

        k1, k2, k3 = st.columns(3)
        k1.metric("2027 Model GDP Nowcast", f"{r2027.nowcast_point_pct:.2f}%")
        k2.metric("95% Confidence Band", f"{r2027.ci_lower_pct:.2f}% to {r2027.ci_upper_pct:.2f}%")
        k3.metric(
            "MOF Official 2027 Target (4.2% - 5.2%)",
            "WITHIN RANGE" if r2027.within_official_range else "OUTSIDE RANGE",
        )

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=df_res["year"],
                y=df_res["ci_upper_pct"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=df_res["year"],
                y=df_res["ci_lower_pct"],
                mode="lines",
                fill="tonexty",
                fillcolor="rgba(45, 91, 196, 0.15)",  # chart-1 at 15%
                line=dict(width=0),
                name="95% Confidence Interval",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=df_res["year"],
                y=df_res["nowcast_point_pct"],
                mode="lines+markers",
                name="Model GDP Nowcast (%)",
                line=dict(color=C["chart"][3], width=3),
            )
        )
        fig.add_shape(
            type="rect",
            x0=2026.7,
            x1=2027.3,
            y0=4.2,
            y1=5.2,
            fillcolor="rgba(176, 125, 0, 0.25)",  # chart-2 at 25%
            line=dict(color=C["ink"], width=2),
        )
        st.plotly_chart(
            apply_kit_plotly(
                fig,
                "GDP Nowcast Trajectory vs MOF 2027 Target Box (4.2% - 5.2%)",
                440,
            ),
            use_container_width=True,
        )
        st.dataframe(df_res, use_container_width=True)
    except Exception as exc:
        render_error_state(f"GDP Nowcast Error: {exc}")


def render_p06() -> None:
    st.header("06. Trade Partner Analysis & Chokepoint Resilience (Tables 3.7, 3.10, 3.12)")
    st.write(
        "Sankey network analysis of Malaysia's exports and imports by partner and commodity, "
        "Herfindahl-Hirschman Index (HHI) concentration, Global Trade Resilience Index (GTRI 2026), and Strait of Hormuz exposure."
    )
    try:
        summaries, metrics = get_trade_partner_summaries("2026_8m")
        sankey_data = get_sankey_trade_flows()

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Top 3 Partner Share (CN, SG, US)", f"{metrics['top_3_concentration_pct']:.1f}%")
        k2.metric("Trade Concentration (HHI)", f"{metrics['hhi_total_trade']:.0f}")
        k3.metric("GTRI 2026 Global Rank", f"#23 (Score: {metrics['gtri_2026_score']})")
        k4.metric("Strait of Hormuz Crude Transit", f"{metrics['hormuz_crude_transit_pct']:.0f}%")

        fig_sankey = go.Figure(
            data=[
                go.Sankey(
                    node=dict(
                        pad=15,
                        thickness=18,
                        line=dict(color=C["ink"], width=1.5),
                        label=sankey_data["nodes"],
                        color=C["chart"][0],
                    ),
                    link=dict(
                        source=sankey_data["sources"],
                        target=sankey_data["targets"],
                        value=sankey_data["values"],
                        label=sankey_data["labels"],
                        # Ink at 20%. On a transparent background Plotly picks white links.
                        color="rgba(19, 33, 29, 0.2)",
                    ),
                )
            ]
        )
        st.plotly_chart(
            apply_kit_plotly(
                fig_sankey,
                "Malaysia External Trade Sankey Flow (Jan-Aug 2026, RM Million)",
                520,
            ),
            use_container_width=True,
        )

        df_sum = pd.DataFrame([s.model_dump() for s in summaries])
        st.subheader("Major Trading Partner Breakdown (Table 3.7)")
        st.dataframe(df_sum, use_container_width=True)
    except Exception as exc:
        render_error_state(f"Trade Network Error: {exc}")


def render_p07() -> None:
    st.header("07. Inflation Drivers & Producer Price Pass-Through (Tables 3.14 - 3.18)")
    st.write(
        "Models PPI stage-of-processing transmission to consumer prices and simulates Brent crude oil shocks "
        "and BUDI95 / BUDI Diesel subsidy adjustments (Feature Article 1.2)."
    )
    try:
        c1, c2 = st.columns(2)
        with c1:
            brent_shock = st.slider("Brent Crude Oil Price Shock (+USD/bbl)", 0.0, 50.0, 20.0, 5.0)
        with c2:
            sub_ret = st.slider("RON95 & Diesel Subsidy Retention (%)", 0.0, 100.0, 100.0, 10.0)

        sim = simulate_oil_and_subsidy_pass_through(
            brent_shock_usd=brent_shock,
            subsidy_retention_pct=sub_ret,
        )
        df_irf = get_24_month_impulse_response(brent_shock_usd=brent_shock)
        df_series = get_ppi_cpi_stage_comparison()

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Short-Run PPI Impact", f"+{sim.short_run_ppi_impact_ppt:.2f} ppt")
        k2.metric("Short-Run CPI Impact", f"+{sim.short_run_cpi_impact_ppt:.2f} ppt")
        k3.metric("24-Month Long-Run Pass-Through", f"{sim.long_run_pass_through_pct:.1f}%")
        k4.metric("Estimated Fuel Subsidy Obligation", f"RM {sim.subsidy_fiscal_cost_rm_bil:.1f}B")

        col_l, col_r = st.columns(2)
        with col_l:
            fig_irf = go.Figure()
            fig_irf.add_trace(
                go.Scatter(
                    x=df_irf["month"],
                    y=df_irf["pass_through_pct"],
                    mode="lines+markers",
                    name="Cumulative PPI-to-CPI Pass-Through (%)",
                    line=dict(color=C["chart"][3], width=3),
                )
            )
            st.plotly_chart(
                apply_kit_plotly(
                    fig_irf,
                    "24-Month Producer-to-Consumer Cost Pass-Through Curve (Fig 1.2.3)",
                    420,
                ),
                use_container_width=True,
            )

        with col_r:
            df_stage = df_series[df_series["series_type"].isin(["PPI_Stage", "CPI_Headline", "CPI_Core"])]
            fig_stage = go.Figure(
                go.Bar(
                    x=df_stage["category"],
                    y=df_stage["y2026"],
                    marker_color=C["chart"][0],
                )
            )
            st.plotly_chart(
                apply_kit_plotly(
                    fig_stage,
                    "2026 PPI Stage of Processing vs CPI Categories (% YoY)",
                    420,
                ),
                use_container_width=True,
            )

        st.dataframe(df_series, use_container_width=True)
    except Exception as exc:
        render_error_state(f"Inflation Drivers Error: {exc}")


def render_p08() -> None:
    st.header("08. Labour Market Clustering & Skills Gap View (Tables 3.19 - 3.22)")
    st.write(
        "Clusters industries by employment growth, vacancies, placements, and labour productivity "
        "to pinpoint structural skills mismatches."
    )
    try:
        records = run_labour_market_clustering()
        if not records:
            render_empty_state("No labour market clustering data available.")
            return

        df_lab = pd.DataFrame([r.model_dump() for r in records])
        top_gap = records[0]

        k1, k2, k3 = st.columns(3)
        k1.metric("Highest Skills Gap Sector", top_gap.sector)
        k2.metric("Top Vacancy-to-Placement Ratio", f"{top_gap.vacancy_to_placement_ratio:.1f}x")
        k3.metric("Total 2026 Vacancies (Table 3.22)", "195.7k vs 74.9k Placements")

        fig = px.scatter(
            df_lab,
            x="employment_growth_pct",
            y="vacancy_to_placement_ratio",
            size="vacancies_2026_k",
            color="cluster_label",
            hover_name="sector",
            color_discrete_sequence=[
                C["chart"][3],
                C["chart"][1],
                C["chart"][0],
            ],
        )
        st.plotly_chart(
            apply_kit_plotly(
                fig,
                "Industry Skills Gap Clustering: Employment Growth vs Vacancy/Placement Ratio",
                460,
            ),
            use_container_width=True,
        )
        st.dataframe(df_lab, use_container_width=True)
    except Exception as exc:
        render_error_state(f"Labour Clustering Error: {exc}")


def render_p09() -> None:
    st.header("09. Banking Stress, Bond Yields & Credit Anomaly Detection (Tables 4.3, 4.4, 4.6)")
    st.write(
        "Evaluates sectoral credit growth across Commercial and Islamic banks with Z-score anomaly detection, "
        "alongside MGS and 5-Year Corporate Bond yield spreads."
    )
    try:
        z_thresh = st.slider("Credit Growth Anomaly Z-Score Threshold", 0.8, 2.5, 1.35, 0.05)
        stress_list, df_yields, kpis = analyze_banking_stress_and_anomalies(z_threshold=z_thresh)
        df_stress = pd.DataFrame([s.model_dump() for s in stress_list])

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Gross Impaired Loans Ratio", f"{kpis['gross_impaired_loans_ratio_pct']:.1f}%")
        k2.metric("Household Debt-to-GDP", f"{kpis['household_debt_to_gdp_pct']:.1f}% (DSR: 32.1%)")
        k3.metric("5Y AAA vs MGS Spread (Jul 2026)", f"{kpis['aaa_5y_spread_bps']:.0f} bps")
        k4.metric("5Y BBB vs MGS Spread (Jul 2026)", f"{kpis['bbb_5y_spread_bps']:.0f} bps")

        c1, c2 = st.columns(2)
        with c1:
            fig_z = go.Figure(
                go.Bar(
                    x=df_stress["z_score"],
                    y=df_stress["sector"],
                    orientation="h",
                    marker_color=[
                        C["chart"][3] if anom else C["chart"][0]
                        for anom in df_stress["is_anomaly"]
                    ],
                )
            )
            st.plotly_chart(
                apply_kit_plotly(
                    fig_z,
                    "Sectoral Credit Growth Z-Score (Red = Flagged Anomaly)",
                    460,
                ),
                use_container_width=True,
            )

        with c2:
            months = ["jan_2026", "feb_2026", "mar_2026", "apr_2026", "may_2026", "jun_2026", "jul_2026"]
            fig_y = go.Figure()
            # Eight series, five kit colours: colour by order within each type,
            # solid for Government, dashed for Corporate.
            type_count = {}
            for _, r in df_yields.iterrows():
                n = type_count.get(r["type"], 0)
                type_count[r["type"]] = n + 1
                fig_y.add_trace(
                    go.Scatter(
                        x=months,
                        y=[float(r[m]) for m in months],
                        mode="lines+markers",
                        name=str(r["instrument"]),
                        line=dict(
                            color=C["chart"][n % 5],
                            dash="solid" if r["type"] == "Government" else "dash",
                        ),
                    )
                )
            st.plotly_chart(
                apply_kit_plotly(
                    fig_y,
                    "2026 MGS & 5-Year Corporate Bond Yield Curves (Table 4.4)",
                    460,
                ),
                use_container_width=True,
            )

        st.subheader("Sectoral Loans & Anomaly Table (Commercial + Islamic)")
        st.dataframe(df_stress, use_container_width=True)
    except Exception as exc:
        render_error_state(f"Banking Stress Error: {exc}")


def render_p10() -> None:
    st.header("10. SDG Progress Tracker & Lagging Goal Flagging (Table 5.1)")
    st.write(
        "Scores Malaysia's Sustainable Development Goals (SDGs 1 to 17) per indicator and flags regressing metrics."
    )
    try:
        scores, goal_summary, counts = evaluate_sdg_progress()
        df_ind = pd.DataFrame([s.model_dump() for s in scores])

        k1, k2, k3 = st.columns(3)
        k1.metric("Improving Indicators", str(counts["Improving"]))
        k2.metric("Stagnant Indicators", str(counts["Stagnant"]))
        k3.metric("Lagging / Regressing Indicators", str(counts["Lagging / Regressing"]))

        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                name="Improving",
                x=goal_summary["sdg_goal"],
                y=goal_summary["improving"],
                marker_color=C["chart"][0],
            )
        )
        fig.add_trace(
            go.Bar(
                name="Stagnant",
                x=goal_summary["sdg_goal"],
                y=goal_summary["stagnant"],
                marker_color=C["chart"][1],
            )
        )
        fig.add_trace(
            go.Bar(
                name="Lagging / Regressing",
                x=goal_summary["sdg_goal"],
                y=goal_summary["lagging"],
                marker_color=C["chart"][3],
            )
        )
        fig.update_layout(barmode="stack")
        st.plotly_chart(
            apply_kit_plotly(
                fig,
                "SDG Indicator Progress Breakdown Across Goals 1 - 17 (Table 5.1)",
                460,
            ),
            use_container_width=True,
        )

        st.subheader("Flagged Lagging / Regressing Indicators")
        df_lag = df_ind[df_ind["status"] == "Lagging / Regressing"]
        if df_lag.empty:
            render_empty_state("No lagging indicators found.")
        else:
            st.dataframe(df_lag, use_container_width=True)

        st.subheader("Goal-Level Health Scorecard")
        st.dataframe(goal_summary, use_container_width=True)
    except Exception as exc:
        render_error_state(f"SDG Tracker Error: {exc}")


if selected_project.startswith("01."):
    render_p01()
elif selected_project.startswith("02."):
    render_p02()
elif selected_project.startswith("03."):
    render_p03()
elif selected_project.startswith("04."):
    render_p04()
elif selected_project.startswith("05."):
    render_p05()
elif selected_project.startswith("06."):
    render_p06()
elif selected_project.startswith("07."):
    render_p07()
elif selected_project.startswith("08."):
    render_p08()
elif selected_project.startswith("09."):
    render_p09()
elif selected_project.startswith("10."):
    render_p10()
