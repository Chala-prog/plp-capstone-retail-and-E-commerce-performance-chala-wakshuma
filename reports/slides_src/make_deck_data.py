"""Create deck_data.json (chart data for build_deck.js) from outputs/tables. Run: python make_deck_data.py && node build_deck.js"""
import json, pathlib, pandas as pd
T = pathlib.Path(__file__).resolve().parents[2] / "outputs" / "tables"
m = pd.read_csv(T / "sql/q1_monthly_trend.csv"); m = m[m.month_status == "full"]
fam = pd.read_csv(T / "sql/q7_family_growth.csv").sort_values("abs_change")
seg = pd.read_csv(T / "rfm_segment_summary.csv")
ct = pd.read_csv(T / "sql/q3_country_growth.csv"); ct = ct[ct.country != "United Kingdom"].sort_values("abs_change", ascending=False).head(6)
json.dump(dict(months=m.year_month.tolist(), net=(m.net_revenue / 1e3).round(0).tolist(),
               fam=dict(l=fam.product_family.tolist(), v=(fam.abs_change / 1e3).round(0).tolist()),
               seg=dict(l=seg.segment.tolist(), c=seg.pct_customers.tolist(), s=seg.pct_spend.tolist()),
               ctry=dict(l=ct.country.tolist(), v=(ct.abs_change / 1e3).round(0).tolist())),
          open(pathlib.Path(__file__).parent / "deck_data.json", "w"))
