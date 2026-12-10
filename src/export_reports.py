"""Phase 5 - Share: reports/stakeholder_summary.xlsx, reports/dashboard.png, reports/visual_report.pdf and the privacy-safe Looker Studio data pack.
Run after notebooks 01-03 (outputs/tables/*.csv must exist)."""
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import FuncFormatter
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from config import *
from utils import connect
from rfm import SEGMENT_ORDER
from queries import get_query

REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True); DASH_DIR.mkdir(parents=True, exist_ok=True)
con = connect(); q = lambda s: pd.read_sql(s, con)

# ---------------------------------------------------------------- privacy: small-cell suppression
cust_n = q("SELECT country, COUNT(DISTINCT customer_key) n FROM sales_lines WHERE customer_key IS NOT NULL GROUP BY country").set_index("country").n
keep = set(cust_n[cust_n >= MIN_CELL].index) | {"United Kingdom"}
def pub_country(c): return c if c in keep else "Other international (<10 customers each)"

ACTIONS = {
 "Champions": "Protect: early access, loyalty perks, no blanket discounts",
 "Loyal": "Grow: cross-sell best-selling families, volume-tier offers",
 "Potential Loyalists": "Convert: second/third-order incentive within 30 days",
 "New Customers": "Onboard: welcome series, product-range guide",
 "Need Attention": "Nudge: reminder before the Sep-Nov peak",
 "About to Sleep": "Reactivate cheaply: email reminder, no discount",
 "At Risk": "Win back: personalised offer + account-manager call (priority)",
 "Can't Lose Them": "Win back personally: senior outreach (highest value per head)",
 "Hibernating": "Low-cost email only; suppress after 2 attempts",
 "Lost": "Do not spend; include in annual newsletter only"}

# ---------------------------------------------------------------- data frames
mon = q("""SELECT year_month, SUM(CASE WHEN line_type='sale' THEN line_total ELSE 0 END) gross,
           -SUM(CASE WHEN line_type='return' THEN line_total ELSE 0 END) returns FROM lines_all GROUP BY year_month ORDER BY 1""")
fam = pd.read_sql(get_query("q7_family_growth"), con)[["product_family", "net_rev_y1", "net_rev_y2"]]
c_all = q(f"""SELECT country, SUM(CASE WHEN invoice_date BETWEEN '{FY1[0]}' AND '{FY1[1]}' THEN line_total END) y1,
              SUM(CASE WHEN invoice_date BETWEEN '{FY2[0]}' AND '{FY2[1]}' THEN line_total END) y2 FROM lines_all GROUP BY country""")
c_all["country_group"] = c_all.country.map(pub_country)
ctry = c_all.groupby("country_group")[["y1", "y2"]].sum().reset_index().merge(
    cust_n.reset_index().assign(country_group=lambda d: d.country.map(pub_country)).groupby("country_group").n.sum().reset_index(), how="left")
ctry = ctry.sort_values("y2", ascending=False)
prod = pd.read_sql(get_query("q2_top_products_pareto"), con)
tot_net = q("SELECT SUM(line_total) v FROM lines_all").iloc[0, 0]
seg = pd.read_csv(OUT_TAB / "rfm_segment_summary.csv", index_col=0).reindex(SEGMENT_ORDER)
sc = pd.read_csv(OUT_TAB / "kpi_scorecard.csv")
scen = pd.read_csv(OUT_TAB / "scenario_winback.csv")
log = pd.read_csv(OUT_TAB / "cleaning_log.csv")

# ================================================================ EXCEL
wb = Workbook()
HFILL = PatternFill("solid", fgColor="1F3A5F"); HFONT = Font(name="Arial", bold=True, color="FFFFFF", size=10)
BASE = Font(name="Arial", size=10); BOLD = Font(name="Arial", size=10, bold=True); INPUT = Font(name="Arial", size=10, color="0000FF")
thin = Side(style="thin", color="D0D5DB"); BORDER = Border(bottom=thin)
GBP, PCT, INT = '£#,##0;[Red]-£#,##0', '0.0%;[Red]-0.0%', '#,##0'

def sheet(ws, title, subtitle, headers, widths, row0=4):
    ws["A1"] = title; ws["A1"].font = Font(name="Arial", size=14, bold=True, color="1F3A5F")
    ws["A2"] = subtitle; ws["A2"].font = Font(name="Arial", size=9, italic=True, color="666666")
    for j, (h, w) in enumerate(zip(headers, widths), 1):
        c = ws.cell(row=row0, column=j, value=h); c.font = HFONT; c.fill = HFILL
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center" if j > 1 else "left")
        ws.column_dimensions[L(j)].width = w
    ws.row_dimensions[row0].height = 32; ws.freeze_panes = ws.cell(row=row0 + 1, column=2)
def put(ws, r, c, v, fmt=None, font=BASE):
    cell = ws.cell(row=r, column=c, value=v); cell.font = font; cell.border = BORDER
    if fmt: cell.number_format = fmt
    return cell

# --- Read Me
ws = wb.active; ws.title = "Read Me"
lines = ["Retail & E-commerce Performance - Stakeholder Summary Workbook",
 "Source: Online Retail II, UCI Machine Learning Repository (Chen, 2012), CC BY 4.0. UK online gift retailer, 1 Dec 2009 - 9 Dec 2011. GBP.",
 "Trading year 1 = Dec 2009-Nov 2010; trading year 2 = Dec 2010-Nov 2011 (both complete 12-month windows; Dec 2011 is partial and excluded from YoY).",
 "Revenue = merchandise only (postage, fees, manual lines excluded). Net revenue = gross - returns. Prices assumed ex-VAT.",
 "Privacy: aggregates only. No customer IDs. Countries with fewer than 10 customers are grouped as 'Other international'.",
 "Reproduce: run `python run_all.py` in the repository; every number here is generated by src/export_reports.py.",
 "Colour code: black = calculated by formula or source data; blue = editable assumption (Win-back Scenarios sheet).",
 "Data are 14+ years old: use for method and structural patterns, not for current-day sizing.",
 f"Live Looker Studio dashboard: {DASHBOARD_URL}",
 "Sheets: Summary Table (start here - filterable) | KPI Scorecard | Monthly Trend | Product Families | Countries | Top Products | RFM Segments | Win-back Scenarios | Cleaning Log"]
for i, t in enumerate(lines, 1):
    c = ws.cell(row=i, column=1, value=t); c.font = Font(name="Arial", size=14 if i == 1 else 10, bold=(i == 1), color="1F3A5F" if i == 1 else "000000")
    c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 130

# --- Summary Table: one flat, filterable table (product families + countries)
ws = wb.create_sheet("Summary Table")
sheet(ws, "Summary table - growth by product family and country (use the filter arrows in row 4)",
      "Net revenue = gross - returns, trading year 1 (Dec09-Nov10) vs year 2 (Dec10-Nov11). Countries with < 10 customers are pooled for privacy.",
      ["Dimension", "Item", "Customers", "Net revenue Y1", "Net revenue Y2", "Change (GBP)", "Growth %", "Share of Y2 (within dimension)", "Direction"],
      [18, 40, 12, 16, 16, 14, 11, 20, 12])
flat = ([("Product family", r.product_family, None, r.net_rev_y1, r.net_rev_y2) for r in fam.itertuples()]
        + [("Country", r.country_group, r.n, r.y1, r.y2) for r in ctry.itertuples()])
n_flat = len(flat); last_flat = 4 + n_flat
for i, (dim, item, cust, a_, b_) in enumerate(flat, 5):
    put(ws, i, 1, dim, font=BOLD); put(ws, i, 2, item)
    if pd.notna(cust): put(ws, i, 3, int(cust), INT)
    put(ws, i, 4, round(a_), GBP); put(ws, i, 5, round(b_), GBP)
    put(ws, i, 6, f"=E{i}-D{i}", GBP); put(ws, i, 7, f"=IFERROR(E{i}/D{i}-1,\"\")", PCT)
    put(ws, i, 8, f"=E{i}/SUMIF($A$5:$A${last_flat},A{i},$E$5:$E${last_flat})", PCT)
    put(ws, i, 9, f'=IF(F{i}>0,"Growing","Declining")')
ws.auto_filter.ref = f"A4:I{last_flat}"

# --- KPI scorecard
ws = wb.create_sheet("KPI Scorecard")
sheet(ws, "KPI Scorecard", "Precise definitions in column B. YoY = year 2 / year 1 - 1 (relative change; for % KPIs this is a relative, not percentage-point, change).",
      ["KPI", "Definition", "Year 1 (Dec09-Nov10)", "Year 2 (Dec10-Nov11)", "YoY change", "Whole period"], [38, 78, 16, 16, 12, 16])
for i, r in enumerate(sc.itertuples(index=False), 5):
    name = r[0]; fmt = GBP if "(£)" in name else (INT if ("Orders" in name or "customers" in name.lower() or "(#)" in name or "Units" in name) else '0.0')
    if "(%)" in name: fmt = '0.0'
    put(ws, i, 1, name, font=BOLD); c = put(ws, i, 2, r[1]); c.alignment = Alignment(wrap_text=True, vertical="top")
    for j, v in zip((3, 4, 6), (r[2], r[3], r[4])):
        if pd.notna(v): put(ws, i, j, float(v), fmt)
    if pd.notna(r[2]): put(ws, i, 5, f"=IFERROR(D{i}/C{i}-1,\"\")", PCT)
    ws.row_dimensions[i].height = 30

# --- Monthly trend
ws = wb.create_sheet("Monthly Trend")
sheet(ws, "Monthly Trend", "Net revenue = gross - returns. Dec-2011 is partial (to 9 Dec) - do not read as a decline.",
      ["Month", "Gross revenue", "Returns", "Net revenue", "MoM growth", "3-month moving avg", "Status"], [12, 16, 14, 16, 12, 18, 18])
for i, r in enumerate(mon.itertuples(index=False), 5):
    put(ws, i, 1, r.year_month, font=BOLD); put(ws, i, 2, round(r.gross), GBP); put(ws, i, 3, round(r.returns), GBP)
    put(ws, i, 4, f"=B{i}-C{i}", GBP)
    if i > 5: put(ws, i, 5, f"=D{i}/D{i-1}-1", PCT)
    if i > 6: put(ws, i, 6, f"=AVERAGE(D{i-2}:D{i})", GBP)
    put(ws, i, 7, "partial month" if r.year_month == "2011-12" else "full")
last = 4 + len(mon)
ws.cell(row=last + 2, column=1, value="Year 1 net (Dec09-Nov10)").font = BOLD; put(ws, last + 2, 4, "=SUM(D5:D16)", GBP, BOLD)
ws.cell(row=last + 3, column=1, value="Year 2 net (Dec10-Nov11)").font = BOLD; put(ws, last + 3, 4, "=SUM(D17:D28)", GBP, BOLD)
ws.cell(row=last + 4, column=1, value="YoY growth").font = BOLD; put(ws, last + 4, 4, f"=D{last+3}/D{last+2}-1", PCT, BOLD)
ws.cell(row=last + 5, column=1, value="Sep-Nov share of year-2 net").font = BOLD; put(ws, last + 5, 4, f"=SUM(D26:D28)/D{last+3}", PCT, BOLD)

# --- Families, Countries
def growth_sheet(name, title, sub, label, df, extra_cust=None):
    ws = wb.create_sheet(name)
    hdr = [label] + (["Customers"] if extra_cust else []) + ["Net revenue Y1", "Net revenue Y2", "Change (£)", "Growth %", "Share of Y2"]
    sheet(ws, title, sub, hdr, [36] + ([12] if extra_cust else []) + [16, 16, 14, 12, 12])
    off = 1 if extra_cust else 0; n = len(df); r0 = 5; r1 = r0 + n - 1
    for i, r in enumerate(df.itertuples(index=False), r0):
        put(ws, i, 1, r[0], font=BOLD)
        if extra_cust: put(ws, i, 2, int(r[3]) if pd.notna(r[3]) else None, INT)
        put(ws, i, 2 + off, round(r[1]), GBP); put(ws, i, 3 + off, round(r[2]), GBP)
        a, b = L(2 + off), L(3 + off)
        put(ws, i, 4 + off, f"={b}{i}-{a}{i}", GBP); put(ws, i, 5 + off, f"=IFERROR({b}{i}/{a}{i}-1,\"\")", PCT)
        put(ws, i, 6 + off, f"={b}{i}/SUM({b}${r0}:{b}${r1})", PCT)
    t = r1 + 1; put(ws, t, 1, "Total", font=BOLD)
    for k in (2 + off, 3 + off, 4 + off):
        put(ws, t, k, f"=SUM({L(k)}{r0}:{L(k)}{r1})", GBP, BOLD)
    put(ws, t, 5 + off, f"={L(3+off)}{t}/{L(2+off)}{t}-1", PCT, BOLD)
growth_sheet("Product Families", "Product-mix growth", "Families are inferred from description keywords (no category field in the source) - see README limitations.",
             "Product family", fam.sort_values("net_rev_y2", ascending=False), None)
growth_sheet("Countries", "Regional growth", "Countries with < 10 customers are pooled for privacy. Percent growth on small bases is volatile - read with the Change (£) column.",
             "Country", ctry[["country_group", "y1", "y2", "n"]], True)

# --- Top products
ws = wb.create_sheet("Top Products")
sheet(ws, "Top 15 products by net revenue (whole period)", "Product descriptions are catalogue text, not personal data.",
      ["Rank", "Stock code", "Description", "Product family", "Net revenue", "Net units", "Share of total net", "Cumulative share"], [7, 12, 40, 26, 14, 12, 14, 14])
ws.cell(row=2, column=6)
for i, r in enumerate(prod.itertuples(index=False), 5):
    put(ws, i, 1, r.rnk, INT); put(ws, i, 2, r.stock_code); put(ws, i, 3, r.description); put(ws, i, 4, r.product_family)
    put(ws, i, 5, r.net_revenue, GBP); put(ws, i, 6, r.net_units, INT)
    put(ws, i, 7, f"=E{i}/$J$1", PCT); put(ws, i, 8, f"=SUM(E$5:E{i})/$J$1", PCT)
ws["I1"] = "Total net revenue (all products):"; ws["I1"].font = BOLD; ws["J1"] = round(tot_net); ws["J1"].number_format = GBP; ws["J1"].font = BASE
ws.column_dimensions["I"].width = 30; ws.column_dimensions["J"].width = 16

# --- RFM
ws = wb.create_sheet("RFM Segments")
sheet(ws, "RFM customer segments (registered customers, whole period)", "R,F,M scored 1-5 by quintile. Frequency = distinct invoices; Monetary = gross - returns. Snapshot date 10 Dec 2011.",
      ["Segment", "Customers", "% of customers", "Net spend", "% of spend", "Spend per customer", "Median days since last order", "Recommended action"], [20, 12, 14, 16, 12, 16, 18, 62])
for i, (s, r) in enumerate(seg.iterrows(), 5):
    put(ws, i, 1, s, font=BOLD); put(ws, i, 2, int(r.customers), INT); put(ws, i, 3, f"=B{i}/SUM(B$5:B$14)", PCT)
    put(ws, i, 4, round(r.spend), GBP); put(ws, i, 5, f"=D{i}/SUM(D$5:D$14)", PCT); put(ws, i, 6, f"=D{i}/B{i}", GBP)
    put(ws, i, 7, float(r.med_recency), INT); put(ws, i, 8, ACTIONS[s])
put(ws, 15, 1, "Total", font=BOLD); put(ws, 15, 2, "=SUM(B5:B14)", INT, BOLD); put(ws, 15, 4, "=SUM(D5:D14)", GBP, BOLD)

# --- Scenarios (editable)
ws = wb.create_sheet("Win-back Scenarios")
sheet(ws, "Win-back campaign - scenario sizing (assumptions, not forecasts)", "Pool = 'At Risk' + 'Can't Lose Them' customers with Monetary score >= 4. Blue cells are editable assumptions.",
      ["Item", "Low", "Base", "High", "Note"], [46, 14, 14, 14, 70])
pool = scen.iloc[0]
items = [("Customers in win-back pool", [int(pool.pool_customers)] * 3, INT, False, "Counted from the rfm table"),
         ("Pool net spend in trading year 1 (pre-lapse run-rate)", [round(pool.pool_year1_net_spend)] * 3, GBP, False, "Observed"),
         ("Pool net spend in trading year 2", [round(pool.pool_year2_net_spend)] * 3, GBP, False, "Observed: shows the lapse"),
         ("Reactivation rate", list(scen.reactivation_rate), PCT, True, "ASSUMPTION: share of pool that places an order after the campaign"),
         ("Share of prior spend recovered by reactivated customers", list(scen.share_of_prior_spend_recovered), PCT, True, "ASSUMPTION: reactivated customers return at part of former run-rate"),
         ("Discount cost rate", list(scen.discount_cost_rate), PCT, True, "ASSUMPTION: promotional discount as % of recovered revenue")]
for i, (nm, vals, fmt, is_in, note) in enumerate(items, 5):
    put(ws, i, 1, nm, font=BOLD)
    for j, v in enumerate(vals, 2): put(ws, i, j, v, fmt, INPUT if is_in else BASE)
    put(ws, i, 5, note)
rows = [("Incremental net revenue", "={c}6*{c}8*{c}9", GBP), ("Discount cost", "={c}12*{c}10", GBP), ("Net gain after discount", "={c}12-{c}13", GBP),
        ("As % of year-2 net revenue", "={c}14/'KPI Scorecard'!$D$7", PCT)]
for k, (nm, f, fmt) in enumerate(rows, 12):
    put(ws, k, 1, nm, font=BOLD)
    for j, c in enumerate("BCD", 2): put(ws, k, j, f.format(c=c), fmt, BOLD)
ws.cell(row=17, column=1, value="Not included: campaign execution cost, account-manager time, cannibalisation. Treat as an order-of-magnitude range.").font = Font(name="Arial", size=9, italic=True)

# --- Cleaning log
ws = wb.create_sheet("Cleaning Log")
sheet(ws, "Cleaning log", "Output of clean_retail(): every raw row is accounted for (step 12 reconciles to 1,067,371).",
      ["Step", "Dimension", "Rule", "Rows before", "Rows affected", "Rows after", "Action"], [7, 14, 90, 14, 14, 14, 14])
for i, r in enumerate(log.itertuples(index=False), 5):
    for j, v in enumerate([r.step, r.dimension, r.rule, r.rows_before, r.rows_affected, r.rows_after, r.action], 1):
        put(ws, i, j, v, INT if j in (4, 5, 6) else None)
# --- autofilter on every table sheet so non-technical users can filter/sort
def af(name, last_row, ncols):
    w = wb[name]; w.auto_filter.ref = f"A4:{L(ncols)}{last_row}"
af("KPI Scorecard", 4 + len(sc), 6); af("Monthly Trend", 4 + len(mon), 7); af("Product Families", 4 + len(fam), 6)
af("Countries", 4 + len(ctry), 7); af("Top Products", 4 + len(prod), 8); af("RFM Segments", 14, 8); af("Cleaning Log", 4 + len(log), 7)
wb.save(REPORTS / "stakeholder_summary.xlsx")

# ================================================================ LOOKER STUDIO DATA PACK
rfm = q("SELECT customer_key, segment FROM rfm")
f = q("""SELECT year_month, country, product_family, line_type, SUM(line_total) v, SUM(quantity) u FROM lines_all GROUP BY 1,2,3,4""")
f["country_group"] = f.country.map(pub_country); f["month_start"] = f.year_month + "-01"
f["gross_revenue"] = np.where(f.line_type == "sale", f.v, 0.0); f["returns_value"] = np.where(f.line_type == "return", -f.v, 0.0)
f["units_sold"] = np.where(f.line_type == "sale", f.u, 0)
f["trading_year"] = np.select([f.month_start.between("2009-12-01", "2010-11-30"), f.month_start.between("2010-12-01", "2011-11-30")],
                              ["Year 1 (Dec09-Nov10)", "Year 2 (Dec10-Nov11)"], "Partial (Dec11)")
fact = (f.groupby(["month_start", "trading_year", "country_group", "product_family"], as_index=False)
          [["gross_revenue", "returns_value", "units_sold"]].sum().round(2))
fact["net_revenue"] = (fact.gross_revenue - fact.returns_value).round(2)
fact.to_csv(DASH_DIR / "fact_sales_month_country_family.csv", index=False)

o = q("SELECT invoice_date, customer_key, country, n_lines, units, order_value FROM invoices")
o = o.merge(rfm, how="left", on="customer_key")
o["segment"] = o.segment.fillna("Guest (no customer ID)"); o["country_group"] = o.country.map(pub_country); o["orders"] = 1
o["month_start"] = o.invoice_date.str[:7] + "-01"
o[["invoice_date", "month_start", "country_group", "segment", "orders", "units", "order_value"]].to_csv(DASH_DIR / "fact_orders.csv", index=False)  # no customer_key, no invoice no.

segout = seg.reset_index().rename(columns={"index": "segment"})
segout["recommended_action"] = segout.segment.map(ACTIONS)
segout[["segment", "customers", "spend", "pct_customers", "pct_spend", "avg_spend", "med_recency", "recommended_action"]].round(1).to_csv(DASH_DIR / "rfm_segment_summary.csv", index=False)
print("Dashboard pack rows:", len(fact), len(o), len(segout))


# ================================================================ EXPECTED DASHBOARD VALUES (reconciliation table)
# What every Looker Studio tile must show, computed from the SAME CSVs that are uploaded to Looker Studio.
wins = {"Year 1 (Dec 2009 - Nov 2010)": ("2009-12-01", "2010-11-30"), "Year 2 (Dec 2010 - Nov 2011)": ("2010-12-01", "2011-11-30"),
        "All data (1 Dec 2009 - 9 Dec 2011)": ("2009-12-01", "2011-12-09")}
exp = []
for wname, (lo, hi) in wins.items():
    ff = fact[(fact.month_start >= lo[:7] + "-01") & (fact.month_start <= hi)]
    oo = o[(o.invoice_date >= lo) & (o.invoice_date <= hi)]
    orders = oo.orders.sum(); gross = ff.gross_revenue.sum(); ret = ff.returns_value.sum()
    exp += [(wname, "Net revenue", "fact_sales_month_country_family.csv", "SUM(net_revenue)", round(ff.net_revenue.sum(), 0)),
            (wname, "Gross revenue", "fact_sales_month_country_family.csv", "SUM(gross_revenue)", round(gross, 0)),
            (wname, "Returns value", "fact_sales_month_country_family.csv", "SUM(returns_value)", round(ret, 0)),
            (wname, "Return rate (%)", "fact_sales_month_country_family.csv", "SUM(returns_value)/SUM(gross_revenue)", round(100 * ret / gross, 2)),
            (wname, "Orders", "fact_orders.csv", "SUM(orders)", int(orders)),
            (wname, "Order value total (= GROSS revenue, not net)", "fact_orders.csv", "SUM(order_value)", round(oo.order_value.sum(), 0)),
            (wname, "Average order value", "fact_orders.csv", "SUM(order_value)/SUM(orders)", round(oo.order_value.sum() / orders, 1)),
            (wname, "Units per order", "fact_orders.csv", "SUM(units)/SUM(orders)", round(oo.units.sum() / orders, 1)),
            (wname, "Guest share of revenue (%)", "fact_orders.csv", "SUM(order_value) where segment = Guest / SUM(order_value)",
             round(100 * oo[oo.segment.str.startswith("Guest")].order_value.sum() / oo.order_value.sum(), 1))]
exp = pd.DataFrame(exp, columns=["date_range", "tile", "use_data_source", "formula", "expected_value"])
exp.to_csv(DASH_DIR / "expected_dashboard_values.csv", index=False)
print(exp.pivot(index="tile", columns="date_range", values="expected_value").to_string())

# ================================================================ DASHBOARD PREVIEW (PNG mock-up of Looker Studio layout)
NAVY, TEAL, ORANGE, GREY = "#1F3A5F", "#2A9D8F", "#E76F51", "#9AA5B1"
gbp = FuncFormatter(lambda x, _: f"£{x/1e6:.1f}m" if abs(x) >= 1e6 else f"£{x/1e3:.0f}k")
k = sc.set_index("KPI"); y2 = "Trading year 2 (Dec10-Nov11)"
fig = plt.figure(figsize=(14, 8.2), facecolor="#F4F6F8"); gs = GridSpec(4, 6, figure=fig, height_ratios=[.35, .75, 2, 2.2], hspace=.55, wspace=.45)
fig.text(.02, .965, "Retail & E-commerce Performance  |  Trading year 2 (Dec 2010 - Nov 2011)", fontsize=15, fontweight="bold", color=NAVY)
fig.text(.02, .935, f"Static layout preview. Live Looker Studio dashboard: {DASHBOARD_URL}  |  Filters: date range, country group, product family.", fontsize=9, color="#555")
for i, t in enumerate(["Date range: Dec10 - Nov11 v", "Country group: All v", "Product family: All v"]):
    ax = fig.add_subplot(gs[0, i * 2:(i + 1) * 2]); ax.axis("off")
    ax.text(0, .5, t, fontsize=9, va="center", bbox=dict(boxstyle="round,pad=.5", fc="white", ec=GREY))
tiles = [("Net revenue", f"£{k.loc['Net revenue (£)', y2]/1e6:.2f}m", k.loc["Net revenue (£)", "YoY change (%)"]),
         ("Orders", f"{k.loc['Orders', y2]:,.0f}", k.loc["Orders", "YoY change (%)"]),
         ("Avg order value", f"£{k.loc['Average order value (£)', y2]:,.0f}", k.loc["Average order value (£)", "YoY change (%)"]),
         ("Units per order", f"{k.loc['Units per order', y2]:,.0f}", k.loc["Units per order", "YoY change (%)"]),
         ("Guest share of revenue", f"{k.loc['Guest share of revenue (%)', y2]:.1f}%", k.loc["Guest share of revenue (%)", "YoY change (%)"]),
         ("Return rate", f"{k.loc['Return rate (%)', y2]:.1f}%", k.loc["Return rate (%)", "YoY change (%)"])]
for i, (t, v, d) in enumerate(tiles):
    ax = fig.add_subplot(gs[1, i]); ax.axis("off"); ax.add_patch(plt.Rectangle((0, 0), 1, 1, fc="white", ec="#D0D5DB", transform=ax.transAxes))
    ax.text(.08, .75, t, fontsize=9, color="#555", transform=ax.transAxes); ax.text(.08, .35, v, fontsize=17, fontweight="bold", color=NAVY, transform=ax.transAxes)
    good = (d >= 0) != (t in ("Return rate", "Guest share of revenue"))    # for these two, a rise is the concern
    ax.text(.08, .08, f"{d:+.1f}% vs Y1", fontsize=8.5, color=TEAL if good else ORANGE, transform=ax.transAxes)
ax = fig.add_subplot(gs[2, :4]); mm = mon[mon.year_month < "2011-12"]; ax.plot(mm.year_month, mm.gross - mm.returns, color=NAVY, lw=2, marker="o", ms=3)
ax.set_xticks(range(0, len(mm), 3)); ax.set_xticklabels(mm.year_month[::3], rotation=0, fontsize=8); ax.yaxis.set_major_formatter(gbp); ax.set_title("Net revenue by month (trend)", fontsize=10, loc="left", fontweight="bold")
ax.grid(alpha=.2); [ax.spines[s].set_visible(False) for s in ("top", "right")]
ax = fig.add_subplot(gs[2, 4:]); s_ = seg.iloc[::-1]; ax.barh(s_.index, s_.pct_spend, color=[ORANGE if i in ("At Risk", "Can't Lose Them") else NAVY for i in s_.index])
ax.set_title("% of spend by RFM segment", fontsize=10, loc="left", fontweight="bold"); ax.tick_params(labelsize=7.5); [ax.spines[s].set_visible(False) for s in ("top", "right")]
ax = fig.add_subplot(gs[3, :3]); fm = fam.assign(d=fam.net_rev_y2 - fam.net_rev_y1).sort_values("d"); ax.barh(fm.product_family, fm.d, color=[TEAL if v > 0 else ORANGE for v in fm.d])
ax.xaxis.set_major_formatter(gbp); ax.set_title("Change in net revenue by product family (Y2 vs Y1)", fontsize=10, loc="left", fontweight="bold"); ax.tick_params(labelsize=7.5); [ax.spines[s].set_visible(False) for s in ("top", "right")]
ax = fig.add_subplot(gs[3, 3:]); cc = ctry[ctry.country_group != "United Kingdom"].assign(d=lambda d: d.y2 - d.y1).sort_values("d").tail(10); ax.barh(cc.country_group.str.replace(r" \(<10.*", "", regex=True), cc.d, color=TEAL)
ax.xaxis.set_major_formatter(gbp); ax.set_title("Top-10 non-UK countries by change in net revenue", fontsize=10, loc="left", fontweight="bold"); ax.tick_params(labelsize=7.5); [ax.spines[s].set_visible(False) for s in ("top", "right")]
fig.savefig(REPORTS / "dashboard.png", dpi=130, bbox_inches="tight"); plt.close(fig)
con.close()


# ================================================================ VISUAL REPORT (PDF)
from matplotlib.backends.backend_pdf import PdfPages
pages = [(REPORTS / "dashboard.png", "Dashboard overview (layout of the Looker Studio report)", f"Static layout preview of the live Looker Studio report: {DASHBOARD_URL}. Orange marks risk or decline; teal marks growth."),
         (OUT_FIG / "02_monthly_net_revenue_trend.png", "Growth: a Sep-Nov peak repeats every year", "Net revenue by month with 3-month moving average. December 2011 is partial."),
         (OUT_FIG / "03_yoy_by_month.png", "Growth: year-on-year is only +1.5%", "Two complete trading years (Dec-Nov). Paired t-test p = 0.65: not distinguishable from zero growth."),
         (OUT_FIG / "10_family_growth.png", "Product mix: three ranges grew, candles fell 25%", "Change in net revenue by product family, year 2 vs year 1."),
         (OUT_FIG / "11_country_growth.png", "Regions: the UK is flat; growth comes from export markets", "Non-UK countries with at least 10 customers; small bases make percentages volatile."),
         (OUT_FIG / "08_rfm_segments_customers_vs_spend.png", "Customers: 25% of customers generate 70% of spend", "RFM segments; 344 high-value customers in At Risk / Can't Lose Them have lapsed."),
         (OUT_FIG / "09_rfm_scatter.png", "Segmentation: recency vs frequency", "Bubble size shows spend; sample of 2,500 pseudonymised customers (no identifiers shown)."),
         (OUT_FIG / "04_orders_weekday_hour_heatmap.png", "Timing: orders peak 10:00-15:00 on weekdays", "Virtually no Saturday trading (30 orders in two years).")]
with PdfPages(REPORTS / "visual_report.pdf") as pdf:
    fig = plt.figure(figsize=(11.69, 8.27)); fig.patch.set_facecolor("white")
    fig.text(.08, .62, "Retail & E-commerce Performance", fontsize=30, fontweight="bold", color=NAVY)
    fig.text(.08, .55, "Visual report: growth, product mix and customer value", fontsize=16, color="#555")
    fig.text(.08, .42, "Revenue is flat (+1.5%, p = 0.65) and rests on a concentrated core:\n25% of customers generate 70% of spend, and 344 high-value customers have lapsed.\nTarget a win-back campaign before the Sep-Nov peak.", fontsize=13, color="#1B2430", linespacing=1.6)
    fig.text(.08, .12, "Data: UCI Online Retail II (CC BY 4.0), 1 Dec 2009 - 9 Dec 2011  |  Author: Chala Wakshuma\nAggregated outputs only; customer IDs pseudonymised (see data/README.md)\nLive dashboard: " + DASHBOARD_URL, fontsize=9, color="#777")
    pdf.savefig(fig); plt.close(fig)
    for path, title, cap in pages:
        fig = plt.figure(figsize=(11.69, 8.27)); ax = fig.add_axes([.05, .12, .9, .72]); ax.imshow(plt.imread(path)); ax.axis("off")
        fig.text(.05, .92, title, fontsize=18, fontweight="bold", color=NAVY); fig.text(.05, .06, cap, fontsize=10.5, color="#555")
        pdf.savefig(fig); plt.close(fig)
print("Reports written to", REPORTS)
