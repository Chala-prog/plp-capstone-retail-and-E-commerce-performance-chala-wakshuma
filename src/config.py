"""Central configuration: paths and analysis constants (single source of truth)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data" / "raw" / "online_retail_II.csv"
DB_PATH = ROOT / "data" / "processed" / "retail.db"
SALT_FILE = ROOT / ".salt"                # git-ignored; created on first run
OUT_FIG = ROOT / "outputs" / "figures"
OUT_TAB = ROOT / "outputs" / "tables"
OUT_XLS = ROOT / "outputs" / "excel"
DASH_DIR = ROOT / "dashboard" / "data"
SQL_DIR = ROOT / "sql"
DOCS = ROOT / "docs"

# Analysis windows -----------------------------------------------------------
# Data run 2009-12-01 .. 2011-12-09. Dec-2011 is a partial month, so growth is
# measured on two COMPLETE 12-month "trading years" (Dec-Nov).
DASHBOARD_URL = "https://datastudio.google.com/reporting/2f39a5a0-4813-4f05-99b2-9ae0490305d0"
FY1 = ("2009-12-01", "2010-11-30")
FY2 = ("2010-12-01", "2011-11-30")
SNAPSHOT_DATE = "2011-12-10"   # day after last transaction; used for Recency
MIN_CELL = 10                  # small-cell suppression threshold (privacy)
RANDOM_STATE = 42
