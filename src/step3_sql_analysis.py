"""Phase 4 - Analyse (SQL): execute every sql/*.sql file, print and save results as CSV."""
import re
import pandas as pd
from config import *
from utils import connect

def main():
    con = connect()
    (OUT_TAB / "sql").mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 220, "display.max_columns", 20, "display.max_colwidth", 38)
    query_files = [
        path for path in SQL_DIR.glob("q*.sql")
        if re.fullmatch(r"q\d+_.+\.sql", path.name)
    ]
    for f in sorted(query_files, key=lambda p: int(re.findall(r"q(\d+)_", p.name)[0])):
        sql = f.read_text()
        title = re.search(r"-- title: (.*)", sql).group(1)
        df = pd.read_sql(sql, con)
        df.to_csv(OUT_TAB / "sql" / f"{f.stem}.csv", index=False)
        print(f"\n=== {f.stem}: {title} ===\n{df.to_string(index=False)}")
    con.close()

if __name__ == "__main__":
    main()
