"""
Step 0 - Obtain the raw data (UCI Online Retail II, CC BY 4.0).

Usage:  python src/step0_get_data.py
  * If data/raw/online_retail_II.csv already exists, nothing happens.
  * Else, if data/raw/online_retail_II.xlsx exists, it is converted to CSV.
  * Else the official zip is downloaded from UCI, then converted.
Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii
"""
import io, urllib.request, zipfile
import pandas as pd
from config import RAW_CSV

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
XLSX = RAW_CSV.with_suffix(".xlsx")

def xlsx_to_csv(src):
    sheets = pd.read_excel(src, sheet_name=None, dtype={"Invoice": str, "StockCode": str})   # two sheets: 2009-10 and 2010-11
    df = pd.concat(sheets.values(), ignore_index=True)
    df.to_csv(RAW_CSV, index=False)
    print(f"Wrote {RAW_CSV} ({len(df):,} rows)")

def main():
    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    if RAW_CSV.exists():
        print("Raw CSV already present - nothing to do."); return
    if not XLSX.exists():
        print("Downloading from UCI ...")
        with urllib.request.urlopen(URL) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
        name = next(n for n in z.namelist() if n.lower().endswith(".xlsx"))
        XLSX.write_bytes(z.read(name))
    xlsx_to_csv(XLSX)

if __name__ == "__main__":
    main()
