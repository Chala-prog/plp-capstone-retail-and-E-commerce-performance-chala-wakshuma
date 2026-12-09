"""Checks that sql/queries.sql meets the brief: >= 5 commented queries incl. JOIN, GROUP BY + HAVING, window function."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from queries import load_queries

def test_queries_cover_required_techniques():
    qs = load_queries()
    assert len(qs) >= 5
    assert all(re.search(r"-- title:", q) and re.search(r"-- question:", q) for q in qs.values())   # every query is commented
    assert any(re.search(r"\bJOIN\b", q) for q in qs.values())
    assert any(re.search(r"GROUP BY.*HAVING", q, re.S) for q in qs.values())
    assert any(re.search(r"\bOVER\b", q) for q in qs.values())
