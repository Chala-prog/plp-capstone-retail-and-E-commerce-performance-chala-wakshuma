"""Unit tests for the cleaning function. Run: pytest -q"""
import sqlite3
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
from cleaning import clean_retail, audit_quality
from step1_audit_clean_load import load_clean_tables_to_sqlite

COLS = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "Customer ID", "Country"]
def mk(rows):
    df = pd.DataFrame(rows, columns=COLS); df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"]); return df

RAW = mk([
 ["500001", "10001", " red mug ", 2, "2011-01-05 10:00", 3.0, 111.0, "EIRE"],       # valid sale, messy text
 ["500001", "10001", " red mug ", 2, "2011-01-05 10:00", 3.0, 111.0, "EIRE"],       # exact duplicate
 ["500002", "POST", "POSTAGE", 1, "2011-01-05 10:05", 15.0, 111.0, "EIRE"],          # service line
 ["500003", "10002", "BLUE BAG", -5, "2011-01-06 09:00", 1.0, None, "United Kingdom"],  # invalid qty
 ["500004", "10003", "GREEN JAR", 1, "2011-01-06 09:00", 0.0, None, "United Kingdom"],  # price 0
 ["500005", "10004", "BIG BOX", 100, "2011-01-07 09:00", 2.0, 222.0, "United Kingdom"],  # reversed order ...
 ["C500006", "10004", "BIG BOX", -100, "2011-01-07 09:10", 2.0, 222.0, "United Kingdom"],  # ... cancelled 10 min later
 ["500007", "10005", "TEA CUP", 4, "2011-02-01 09:00", 5.0, 333.0, "United Kingdom"],
 ["C500008", "10005", "TEA CUP", -1, "2011-03-01 09:00", 5.0, 333.0, "United Kingdom"],  # genuine later return
 ["500009", "10006", None, 3, "2011-02-02 09:00", 1.0, 333.0, "United Kingdom"],      # missing description, unknown code
])

def test_reconciliation_and_routing():
    t, log = clean_retail(RAW, salt="x")
    total = sum(len(t[k]) for k in ["sales_lines", "return_lines", "service_lines", "rejected_lines", "reversed_lines"]) + 1  # +1 duplicate
    assert total == len(RAW)
    assert len(t["service_lines"]) == 1 and len(t["rejected_lines"]) == 2 and len(t["reversed_lines"]) == 2
    assert len(t["return_lines"]) == 1 and t["return_lines"].line_total.iloc[0] == -5.0
    assert "step" in log and log.iloc[-1].rule.startswith("sales+returns")

def test_pseudonymisation_and_country():
    t, _ = clean_retail(RAW, salt="x")
    s = t["sales_lines"]
    assert "customer_id" not in s.columns and s.customer_key.dropna().str.startswith("C").all()
    assert "111" not in " ".join(s.customer_key.dropna())          # raw id not recoverable by eye
    assert "Ireland" in set(s.country) and "EIRE" not in set(s.country)
    t2, _ = clean_retail(RAW, salt="y")
    assert set(t2["sales_lines"].customer_key.dropna()) != set(s.customer_key.dropna())   # salt matters

def test_text_standardisation_and_audit():
    t, _ = clean_retail(RAW, salt="x")
    assert (t["sales_lines"].description == t["sales_lines"].description.str.strip().str.upper()).all()
    a = audit_quality(RAW)
    assert set(a.dimension) == {"Completeness", "Validity", "Accuracy", "Consistency", "Uniqueness", "Timeliness"}

def test_clean_tables_are_loaded_with_audit_and_dimensions(tmp_path):
    tables, log = clean_retail(RAW, salt="test-salt")
    audit = audit_quality(RAW)
    db_path = tmp_path / "retail.db"

    counts = load_clean_tables_to_sqlite(tables, audit, log, db_path=db_path)

    assert counts["sales_lines"] == len(tables["sales_lines"])
    with sqlite3.connect(db_path) as con:
        assert con.execute("SELECT COUNT(*) FROM cleaning_log").fetchone()[0] == len(log)
        assert con.execute("SELECT COUNT(*) FROM data_quality_audit").fetchone()[0] == len(audit)
        assert con.execute("SELECT COUNT(*) FROM lines_all").fetchone()[0] == (
            len(tables["sales_lines"]) + len(tables["return_lines"])
        )
