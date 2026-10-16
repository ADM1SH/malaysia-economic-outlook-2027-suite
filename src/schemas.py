from typing import List, Optional
from pydantic import BaseModel, Field


class StateCPIRecord(BaseModel):
    state: str
    region_group: str
    cpi_2022: float
    cpi_2023: float
    cpi_2024: float
    cpi_2025: float
    cpi_2026: float
    food_2022: float
    food_2023: float
    food_2024: float
    food_2025: float
    food_2026: float
    retail_pressure_index: float = Field(default=0.0)


class HYGRChannelMetric(BaseModel):
    period: str
    platform_region: str
    sales_index: float
    orders_index: float
    visitors_index: float
    basket_size_rm: float
    conversion_rate_pct: float
    macro_predicted_index: float


class ETLManifest(BaseModel):
    pdf_sha256: str
    release_edition: str
    extracted_at_iso: str
    tables_extracted: int
    total_rows: int
    table_names: List[str]


class CitationChunk(BaseModel):
    page_number: int
    chapter_title: str
    text_snippet: str
    relevance_score: float


class RAGResponse(BaseModel):
    query: str
    answer: str
    citations: List[CitationChunk]
    backend_used: str


class GDPNowcastResult(BaseModel):
    year: int
    nowcast_point_pct: float
    ci_lower_pct: float
    ci_upper_pct: float
    mof_official_range: str
    within_official_range: bool
    services_growth_pct: float
    ipi_growth_pct: float


class TradePartnerSummary(BaseModel):
    partner: str
    exports_rm_mil: float
    imports_rm_mil: float
    total_trade_rm_mil: float
    net_balance_rm_mil: float
    share_of_total_pct: float


class InflationPassThroughResult(BaseModel):
    brent_shock_usd: float
    short_run_ppi_impact_ppt: float
    short_run_cpi_impact_ppt: float
    long_run_pass_through_pct: float
    subsidy_fiscal_cost_rm_bil: float


class LabourClusterRecord(BaseModel):
    sector: str
    employment_2026_k: float
    employment_growth_pct: float
    vacancies_2026_k: float
    jobs_created_2026_k: float
    placements_2026_k: float
    vacancy_to_placement_ratio: float
    skills_gap_index: float
    cluster_label: str


class BankingStressResult(BaseModel):
    sector: str
    commercial_loans_2025_rm_mil: float
    commercial_loans_2026_rm_mil: float
    islamic_loans_2025_rm_mil: float
    islamic_loans_2026_rm_mil: float
    total_growth_pct: float
    z_score: float
    is_anomaly: bool


class SDGIndicatorScore(BaseModel):
    sdg_goal: str
    indicator_no: str
    description: str
    unit: str
    baseline_year: str
    baseline_val: float
    latest_year: str
    latest_val: float
    polarity: str
    change_pct: float
    status: str
