"""Shared project configuration."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS_ROOT = PROJECT_ROOT.parent
WEB_PARSER_ROOT = EXPERIMENTS_ROOT / "web_parser"
WEB_PARSER_PLUS_ROOT = EXPERIMENTS_ROOT / "web_parser_plus"

DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUTS_DIR = DATA_DIR / "outputs"
REPORTS_DIR = PROJECT_ROOT / "reports"

DEFAULT_SEED = 42
FASTEST_ACCEPTABLE_TOLERANCE = 0.03

CANDIDATE_PARSERS = ("trafilatura_fast", "readability", "justext")

SOURCE_PAGES = WEB_PARSER_ROOT / "data" / "processed" / "wcxb_pages.parquet"
SOURCE_WEB_PARSER_OUTPUTS = WEB_PARSER_ROOT / "data" / "outputs" / "parser_outputs.parquet"
SOURCE_WEB_PARSER_PLUS_OUTPUTS = WEB_PARSER_PLUS_ROOT / "data" / "outputs" / "parser_outputs.parquet"

BASELINE_RESULTS = WEB_PARSER_ROOT / "reports" / "results.csv"
PLUS_RESULTS = WEB_PARSER_PLUS_ROOT / "reports" / "results.csv"
