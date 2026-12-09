"""RFM segmentation (Section 5.8). build_rfm() computes scores; save_rfm() writes table `rfm` to SQLite."""
import numpy as np, pandas as pd
from config import *
from utils import connect

SEGMENT_ORDER = ["Champions", "Loyal", "Potential Loyalists", "New Customers", "Need Attention",
                 "About to Sleep", "At Risk", "Can't Lose Them", "Hibernating", "Lost"]

def segment(r, f):
    if r >= 4:
        return "Champions" if f >= 4 else ("Potential Loyalists" if f >= 2 else "New Customers")
    if r == 3:
        return "Loyal" if f >= 4 else ("Need Attention" if f >= 2 else "About to Sleep")
    if f == 5: return "Can't Lose Them"
    if f == 4 or f == 3: return "At Risk"
    return "Hibernating" if r == 2 else "Lost"

def build_rfm(con):
    q = f"""
    WITH s AS (SELECT customer_key, COUNT(DISTINCT invoice) AS frequency, MAX(invoice_date) AS last_date,
                      SUM(line_total) AS gross
               FROM sales_lines WHERE customer_key IS NOT NULL GROUP BY customer_key),
         r AS (SELECT customer_key, -SUM(line_total) AS returned FROM return_lines
               WHERE customer_key IS NOT NULL GROUP BY customer_key)
    SELECT s.customer_key, s.frequency, s.last_date, s.gross, COALESCE(r.returned,0) AS returned
    FROM s LEFT JOIN r USING(customer_key)"""
    d = pd.read_sql(q, con)
    d["recency_days"] = (pd.Timestamp(SNAPSHOT_DATE) - pd.to_datetime(d["last_date"])).dt.days
    d["monetary"] = (d["gross"] - d["returned"]).clip(lower=0).round(2)
    # quintile scores 1-5 (5 = best); rank(first) breaks ties so qcut always yields 5 bins
    d["R"] = pd.qcut(d["recency_days"].rank(method="first", ascending=False), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    d["F"] = pd.qcut(d["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    d["M"] = pd.qcut(d["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    d["segment"] = [segment(r, f) for r, f in zip(d["R"], d["F"])]
    d["high_value"] = (d["M"] >= 4).astype(int)
    return d.drop(columns=["last_date"])

def save_rfm(con, d):
    con.execute("DROP TABLE IF EXISTS rfm")
    d.to_sql("rfm", con, index=False)   # grain: one row per pseudonymised customer
    con.commit()

def main():
    con = connect()
    d = build_rfm(con)
    save_rfm(con, d)
    summ = (d.groupby("segment").agg(customers=("customer_key", "count"), spend=("monetary", "sum"),
            median_recency=("recency_days", "median"), median_freq=("frequency", "median"))
            .reindex(SEGMENT_ORDER))
    summ["pct_customers"] = (100 * summ.customers / summ.customers.sum()).round(1)
    summ["pct_spend"] = (100 * summ.spend / summ.spend.sum()).round(1)
    print(summ.round(1))
    con.close()

if __name__ == "__main__":
    main()
