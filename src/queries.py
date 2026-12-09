"""Load the named queries from sql/queries.sql."""
import re
from config import SQL_DIR

def load_queries(path=SQL_DIR / "queries.sql") -> dict:
    parts = re.split(r"^-- @query (\w+)\s*$", path.read_text(), flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}

def get_query(name: str) -> str:
    """get_query('q7') or get_query('q7_family_growth')."""
    qs = load_queries()
    hit = [k for k in qs if k == name or k.startswith(name + "_")]
    if len(hit) != 1:
        raise KeyError(f"query {name!r} not found / ambiguous: {hit}")
    return qs[hit[0]]

def title_of(sql: str) -> str:
    return re.search(r"-- title: (.*)", sql).group(1)
