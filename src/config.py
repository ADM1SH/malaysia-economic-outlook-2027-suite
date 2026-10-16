import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR: Path = Path(__file__).resolve().parent.parent
DATA_DIR: Path = BASE_DIR / "data"
CSV_DIR: Path = DATA_DIR / "csv"
RAG_INDEX_DIR: Path = DATA_DIR / "rag_index"
SQLITE_DB_PATH: Path = DATA_DIR / "economic_outlook_2027.sqlite"
HYGR_INDEXED_CSV_PATH: Path = DATA_DIR / "hygr_indexed_matrix.csv"

PDF_REPORT_PATH: Path = Path(
    os.getenv("PDF_REPORT_PATH", "/Users/adamanwar/Desktop/economic-2027.pdf")
)
HYGR_SQL_DUMP_PATH: Path = Path(
    os.getenv(
        "HYGR_SQL_DUMP_PATH",
        "/Users/adamanwar/HYGR-backups/hygr-analytics-cutover-20261012-1434.sql",
    )
)
HYGR_SHOPEE_MY_CSV: Path = Path(
    os.getenv(
        "HYGR_SHOPEE_MY_CSV",
        "/Users/adamanwar/Downloads/HYGR_ShopeeMY_Detail_2026-08-04.csv",
    )
)
HYGR_TIKTOK_MY_CSV: Path = Path(
    os.getenv(
        "HYGR_TIKTOK_MY_CSV",
        "/Users/adamanwar/Downloads/HYGR_TikTokMY_Detail_2026-08-11.csv",
    )
)

LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "http://localhost:1234/v1")
LLM_MODEL_NAME: str = os.getenv("LLM_MODEL_NAME", "qwen2.5-7b-instruct")
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
