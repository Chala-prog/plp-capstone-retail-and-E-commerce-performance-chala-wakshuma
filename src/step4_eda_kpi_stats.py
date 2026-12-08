"""Phase 4 - Analyse (Python): structured EDA, KPI scorecard, statistical tests, scenario sizing."""
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from scipy import stats
from config import *
from utils import connect
from step2_rfm import SEGMENT_ORDER

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 12, "axes.titleweight": "bold", "figure.dpi": 130, "axes.grid": True,
                     "grid.alpha": .25})
NAVY, TEAL, ORANGE, GREY, RED = "#1F3A5F", "#2A9D8F", "#E76F51", "#9AA5B1", "#C0392B"
gbp = FuncFormatter(lambda x, _: f"£{x/1e6:.1f}m" if abs(x) >= 1e6 else f"£{x/1e3:.0f}k")
rng = np.random.default_rng(RANDOM_STATE)
OUT_FIG.mkdir(parents=True, exist_ok=True); OUT_TAB.mkdir(parents=True, exist_ok=True)

def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT_FIG / name, bbox_inches="tight"); plt.close(fig)

con = connect()
q = lambda s: pd.read_sql(s, con)

# ============================================================ 1. KPI SCORECARD
KPI_DEFS = [
 ("Gross revenue (£)", "Sum of quantity x unit price on merchandise sales lines (service lines such as postage excluded; prices assumed ex-VAT)"),
 ("Returns value (£)", "Absolute value of cancellation lines, after netting same-day order reversals"),
 ("Net revenue (£)", "Gross revenue - returns value"),
 ("Return rate (%)", "Returns value / gross revenue"),
 ("Orders", "Count of distinct sales invoices"),
 ("Average order value (£)", "Gross revenue / orders"),
 ("Units per order", "Units sold / orders"),
 ("Active customers", "Distinct registered customers with >= 1 sales invoice in the period (guest checkouts excluded: no ID)"),
 ("Revenue per active customer (£)", "Gross revenue from registered customers / active customers"),
 ("Repeat-customer rate (%)", "Active customers with >= 2 invoices in the period / active customers"),
 ("Guest share of revenue (%)", "Gross revenue on lines with no Customer ID / gross revenue"),
 ("International share of net revenue (%)", "Net revenue outside the United Kingdom / net revenue"),
 ("Top-10 product share of net revenue (%)", "Net revenue of the 10 best-selling stock codes / net revenue"),
]
def kpis(lo, hi):
    w = f"invoice_date BETWEEN '{lo}' AND '{hi}'"
    s = q(f"""SELECT SUM(line_total) g, COUNT(DISTINCT invoice) o, SUM(quantity) u,
              SUM(CASE WHEN has_customer=0 THEN line_total END) guest FROM sales_lines WHERE {w}""").iloc[0]
    r = -q(f"SELECT SUM(line_total) r FROM return_lines WHERE {w}").iloc[0, 0]
    c = q(f"""SELECT COUNT(*) active, SUM(CASE WHEN n>=2 THEN 1 ELSE 0 END) rep, SUM(v) rv FROM
              (SELECT customer_key, COUNT(DISTINCT invoice) n, SUM(line_total) v FROM sales_lines
               WHERE customer_key IS NOT NULL AND {w} GROUP BY customer_key)""").iloc[0]
    intl = q(f"SELECT SUM(CASE WHEN country<>'United Kingdom' THEN line_total END)/SUM(line_total) x FROM lines_all WHERE {w}").iloc[0, 0]
    top10 = q(f"""SELECT SUM(n) FROM (SELECT SUM(line_total) n FROM lines_all WHERE {w} GROUP BY stock_code
                  ORDER BY n DESC LIMIT 10)""").iloc[0, 0]
    net = s.g - r
    vals = [s.g, r, net, 100 * r / s.g, s.o, s.g / s.o, s.u / s.o, c.active, (s.g - s.guest) / c.active,
            100 * c.rep / c.active, 100 * s.guest / s.g, 100 * intl, 100 * top10 / net]
    return vals

sc = pd.DataFrame({"KPI": [k for k, _ in KPI_DEFS], "Definition": [d for _, d in KPI_DEFS],
                   "Trading year 1 (Dec09-Nov10)": kpis(*FY1), "Trading year 2 (Dec10-Nov11)": kpis(*FY2),
                   "Whole period (Dec09-9Dec11)": kpis("2009-12-01", "2011-12-09")})
sc["YoY change (%)"] = ((sc.iloc[:, 3] / sc.iloc[:, 2] - 1) * 100).round(1)
# customer-concentration & RFM KPIs (whole period; registered customers)
rfm = q("SELECT * FROM rfm")
rfm_s = rfm.groupby("segment").agg(customers=("customer_key", "count"), spend=("monetary", "sum"),
        med_recency=("recency_days", "median"), med_freq=("frequency", "median"), avg_spend=("monetary", "mean")).reindex(SEGMENT_ORDER)
rfm_s["pct_customers"] = 100 * rfm_s.customers / rfm_s.customers.sum()
rfm_s["pct_spend"] = 100 * rfm_s.spend / rfm_s.spend.sum()
top_dec = rfm.sort_values("monetary", ascending=False).head(int(len(rfm) * .1)).monetary.sum() / rfm.monetary.sum() * 100
extra = pd.DataFrame([
  ["Top-decile customer share of registered net spend (%)", "Net spend of the top 10% of registered customers / total registered net spend (whole period)", np.nan, np.nan, round(top_dec, 1), np.nan],
  ["Champions share of registered net spend (%)", "RFM segment 'Champions' (R>=4 & F>=4) spend / registered net spend (whole period)", np.nan, np.nan, round(rfm_s.loc["Champions", "pct_spend"], 1), np.nan],
  ["Lapsing high-value customers (#)", "Customers in 'At Risk' or 'Can't Lose Them' RFM segments with Monetary score >= 4 (whole period)", np.nan, np.nan,
   int(((rfm.segment.isin(["At Risk", "Can't Lose Them"])) & (rfm.M >= 4)).sum()), np.nan]], columns=sc.columns)
sc = pd.concat([sc, extra], ignore_index=True)
sc.to_csv(OUT_TAB / "kpi_scorecard.csv", index=False)
rfm_s.round(1).to_csv(OUT_TAB / "rfm_segment_summary.csv")
print(sc.drop(columns="Definition").round(1).to_string(index=False))

# ============================================================ 2. EDA - UNIVARIATE
inv = q("SELECT * FROM invoices")
lines = q("SELECT quantity, unit_price FROM sales_lines").sample(200_000, random_state=RANDOM_STATE)
uni = pd.DataFrame({"order_value": inv.order_value.describe(), "units_per_order": inv.units.describe(),
                    "lines_per_order": inv.n_lines.describe(), "unit_price": lines.unit_price.describe(), "line_quantity": lines.quantity.describe()})
uni.loc["skew"] = [stats.skew(x) for x in (inv.order_value, inv.units, inv.n_lines, lines.unit_price, lines.quantity)]
uni.round(2).to_csv(OUT_TAB / "eda_univariate_summary.csv")
fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
for a, (x, t, c) in zip(ax, [(inv.order_value, "Order value (£, log scale)", NAVY), (inv.units, "Units per order (log scale)", TEAL),
                              (lines.unit_price, "Unit price (£, log scale)", ORANGE)]):
    x = x[x > 0]; a.hist(np.log10(x), bins=50, color=c, alpha=.9)
    a.axvline(np.log10(x.median()), color="k", ls="--", lw=1); a.set_title(t)
    a.set_xticks(np.log10([1, 10, 100, 1000, 10000])[:int(np.log10(x.max()))+2]); a.set_xticklabels(["1", "10", "100", "1k", "10k"][:int(np.log10(x.max()))+2])
    a.text(.97, .92, f"median {x.median():,.1f}\nmean {x.mean():,.1f}", transform=a.transAxes, ha="right", va="top", fontsize=9)
fig.suptitle("Univariate: all three measures are strongly right-skewed (median << mean) -> use medians & log scales", y=1.03, fontsize=11)
save(fig, "01_univariate_distributions.png")

# ============================================================ 3. TIME SERIES
m = q("SELECT * FROM (SELECT year_month, SUM(line_total) net FROM lines_all GROUP BY year_month)")
m["ma3"] = m.net.rolling(3).mean()
fig, ax = plt.subplots(figsize=(10, 4.2))
full = m[m.year_month < "2011-12"]
ax.plot(full.year_month, full.net, color=NAVY, marker="o", lw=2, label="Net revenue")
ax.plot(full.year_month, full.ma3, color=ORANGE, lw=2, ls="--", label="3-month moving average")
ax.plot(m.year_month.iloc[-2:], m.net.iloc[-2:], color=GREY, ls=":", marker="o")
ax.annotate("Dec-11: partial\n(to 9 Dec)", (len(m)-1, m.net.iloc[-1]), xytext=(-60, 25), textcoords="offset points", fontsize=8, color="grey",
            arrowprops=dict(arrowstyle="-", color="grey"))
for i, ym in enumerate(m.year_month):
    if ym[5:] in ("09", "10", "11"): ax.axvspan(i-.5, i+.5, color=TEAL, alpha=.10)
ax.set_xticks(range(0, len(m), 2)); ax.set_xticklabels(m.year_month[::2], rotation=45)
ax.yaxis.set_major_formatter(gbp); ax.set_title("Net revenue by month: a Sep-Nov peak (shaded) repeats every year"); ax.legend(frameon=False)
save(fig, "02_monthly_net_revenue_trend.png")

y1 = m[(m.year_month >= "2009-12") & (m.year_month <= "2010-11")].net.to_numpy()
y2 = m[(m.year_month >= "2010-12") & (m.year_month <= "2011-11")].net.to_numpy()
labs = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
fig, ax = plt.subplots(figsize=(9, 4)); w = .38; x = np.arange(12)
ax.bar(x - w/2, y1, w, color=GREY, label="Year 1 (Dec09-Nov10)"); ax.bar(x + w/2, y2, w, color=NAVY, label="Year 2 (Dec10-Nov11)")
ax.set_xticks(x); ax.set_xticklabels(labs); ax.yaxis.set_major_formatter(gbp); ax.legend(frameon=False)
ax.set_title(f"Year-on-year by month: total growth is only {100*(y2.sum()/y1.sum()-1):+.1f}%")
save(fig, "03_yoy_by_month.png")

# ============================================================ 4. EDA - BIVARIATE
hw = q("""SELECT CAST(strftime('%w',ts) AS INT) wd, CAST(strftime('%H',ts) AS INT) hr, COUNT(*) n FROM
          (SELECT invoice, MIN(invoice_ts) ts FROM sales_lines GROUP BY invoice) GROUP BY wd, hr""")
piv = hw.pivot(index="wd", columns="hr", values="n").reindex(range(7)).fillna(0)
piv.index = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
piv = piv.loc[["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]]
fig, ax = plt.subplots(figsize=(10, 3.4)); im = ax.imshow(piv.values, aspect="auto", cmap="Blues")
ax.set_yticks(range(7)); ax.set_yticklabels(piv.index); ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels(piv.columns)
ax.grid(False); ax.set_xlabel("Hour of day"); ax.set_title("Bivariate (weekday x hour): orders peak 10:00-15:00; virtually no Saturday trading")
fig.colorbar(im, label="Orders"); save(fig, "04_orders_weekday_hour_heatmap.png")
sat = int(piv.loc["Sat"].sum())

rho, p_rho = stats.spearmanr(lines.unit_price, lines.quantity)
fig, ax = plt.subplots(figsize=(6, 4.2))
ax.hexbin(np.log10(lines.unit_price.clip(lower=.01)), np.log10(lines.quantity), gridsize=40, cmap="viridis", mincnt=1, bins="log")
ax.set_xlabel("log10 unit price (£)"); ax.set_ylabel("log10 quantity per line"); ax.grid(False)
ax.set_title(f"Price vs quantity: cheaper items sell in\nbigger lines (Spearman rho = {rho:.2f})")
save(fig, "05_price_vs_quantity_hexbin.png")

top_c = q("SELECT country FROM invoices WHERE customer_key IS NOT NULL GROUP BY country HAVING COUNT(DISTINCT customer_key)>=30 ORDER BY SUM(order_value) DESC LIMIT 7").country.tolist()
sub = inv[inv.country.isin(top_c) & (inv.order_value > 0)]
order = sub.groupby("country").order_value.median().sort_values().index
fig, ax = plt.subplots(figsize=(9, 4))
ax.boxplot([np.log10(sub[sub.country == c].order_value) for c in order], vert=False, tick_labels=list(order), showfliers=False, patch_artist=True,
           boxprops=dict(facecolor=TEAL, alpha=.6), medianprops=dict(color="k"))
ax.set_xticks([1, 2, 3, 4]); ax.set_xticklabels(["£10", "£100", "£1k", "£10k"]); ax.set_title("Order value by country (countries with >= 30 customers; log scale)")
save(fig, "06_order_value_by_country.png")

rc = rfm[["recency_days", "frequency", "monetary"]].corr(method="spearman")
fig, ax = plt.subplots(figsize=(4.4, 3.8)); im = ax.imshow(rc, cmap="RdBu_r", vmin=-1, vmax=1); ax.grid(False)
ax.set_xticks(range(3)); ax.set_xticklabels(["Recency", "Frequency", "Monetary"]); ax.set_yticks(range(3)); ax.set_yticklabels(["Recency", "Frequency", "Monetary"])
for i in range(3):
    for j in range(3): ax.text(j, i, f"{rc.iloc[i, j]:.2f}", ha="center", va="center", color="k")
ax.set_title("Spearman correlation of R, F, M"); save(fig, "07_rfm_correlation.png")

# ============================================================ 5. SEGMENTATION
fig, ax = plt.subplots(figsize=(9, 4.4)); x = np.arange(len(rfm_s)); w = .4
ax.bar(x - w/2, rfm_s.pct_customers, w, color=GREY, label="% of customers"); ax.bar(x + w/2, rfm_s.pct_spend, w, color=NAVY, label="% of net spend")
ax.set_xticks(x); ax.set_xticklabels(rfm_s.index, rotation=35, ha="right"); ax.set_ylabel("%"); ax.legend(frameon=False)
ax.set_title("RFM segments: 25% of customers (Champions) generate 70% of spend")
save(fig, "08_rfm_segments_customers_vs_spend.png")

pal = dict(zip(SEGMENT_ORDER, ["#1F3A5F", "#2A9D8F", "#8AB17D", "#E9C46A", "#F4A261", "#E76F51", "#C0392B", "#7B2D26", "#9AA5B1", "#CFD4DA"]))
sm = rfm.sample(2500, random_state=RANDOM_STATE)
fig, ax = plt.subplots(figsize=(7.5, 4.8))
for sname in SEGMENT_ORDER:
    d = sm[sm.segment == sname]; ax.scatter(d.recency_days, d.frequency, s=np.sqrt(d.monetary.clip(lower=1)) / 2.2, alpha=.55, c=pal[sname], label=sname)
ax.set_yscale("log"); ax.set_xlabel("Recency (days since last order)"); ax.set_ylabel("Frequency (orders, log)"); ax.legend(frameon=False, fontsize=7, ncol=2)
ax.set_title("Segmentation view: recency vs frequency (bubble = spend)"); save(fig, "09_rfm_scatter.png")

fam = pd.read_sql(open(SQL_DIR / "q7_family_growth.sql").read(), con).sort_values("abs_change")
fig, ax = plt.subplots(figsize=(8, 4)); ax.barh(fam.product_family, fam.abs_change, color=[TEAL if v > 0 else RED for v in fam.abs_change])
ax.xaxis.set_major_formatter(gbp); ax.set_title("Net revenue change by product family, year 2 vs year 1"); save(fig, "10_family_growth.png")
ctry = pd.read_sql(open(SQL_DIR / "q3_country_growth.sql").read(), con).sort_values("abs_change")
ctry = ctry[ctry.country != "United Kingdom"]
fig, ax = plt.subplots(figsize=(8, 4.6)); ax.barh(ctry.country, ctry.abs_change, color=[TEAL if v > 0 else RED for v in ctry.abs_change])
ax.xaxis.set_major_formatter(gbp); ax.set_title("Net revenue change by country, year 2 vs year 1 (non-UK, >= 10 customers)"); save(fig, "11_country_growth.png")

# ============================================================ 6. STATISTICAL TESTS
res = {}
d = y2 - y1
sh = stats.shapiro(d); tt = stats.ttest_rel(y2, y1); wl = stats.wilcoxon(y2, y1)
ci = stats.t.interval(.95, len(d) - 1, loc=d.mean(), scale=stats.sem(d))
res["T1_yoy_paired"] = dict(test="Paired t-test (+ Wilcoxon check) on 12 matched monthly net-revenue pairs", mean_diff=d.mean(), ci95=ci,
    t=tt.statistic, p_t=tt.pvalue, p_wilcoxon=wl.pvalue, shapiro_p=sh.pvalue, total_growth_pct=100 * (y2.sum() / y1.sum() - 1))
r_ = inv[(inv.customer_key.notna()) & (inv.order_value > 0)].copy()
r_["intl"] = r_.country != "United Kingdom"
a, b = r_[r_.intl].order_value, r_[~r_.intl].order_value
mw = stats.mannwhitneyu(a, b, alternative="two-sided")
cliff = 2 * mw.statistic / (len(a) * len(b)) - 1
bs = [np.median(rng.choice(a, len(a))) / np.median(rng.choice(b, len(b))) for _ in range(1000)]
res["T2_aov_intl_vs_uk"] = dict(test="Mann-Whitney U on invoice value, international vs UK (registered customers)", n_intl=len(a), n_uk=len(b),
    median_intl=a.median(), median_uk=b.median(), median_ratio=a.median() / b.median(), ratio_ci95=(np.percentile(bs, 2.5), np.percentile(bs, 97.5)),
    U=mw.statistic, p=mw.pvalue, cliffs_delta=cliff)
reg = inv[inv.customer_key.notna()].sort_values("invoice_date").groupby("customer_key").country.last().rename("country")
cx = rfm.merge(reg, left_on="customer_key", right_index=True)
cx["intl"] = np.where(cx.country == "United Kingdom", "UK", "International"); cx["lapsed"] = np.where(cx.R <= 2, "Lapsed (R<=2)", "Active (R>=3)")
tab = pd.crosstab(cx.intl, cx.lapsed); chi = stats.chi2_contingency(tab)
v = np.sqrt(chi.statistic / tab.values.sum())
res["T3_lapse_by_region"] = dict(test="Chi-square test of independence: lapsed vs active by UK / International", table=tab.to_dict(), chi2=chi.statistic, p=chi.pvalue,
    lapsed_pct_uk=100 * tab.loc["UK", "Lapsed (R<=2)"] / tab.loc["UK"].sum(), lapsed_pct_intl=100 * tab.loc["International", "Lapsed (R<=2)"] / tab.loc["International"].sum(), cramers_v=v)
res["EDA_extras"] = dict(spearman_price_qty=rho, saturday_orders=sat)
json.dump(res, open(OUT_TAB / "statistical_tests.json", "w"), indent=2, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
for k, v_ in res.items(): print("\n", k, json.dumps(v_, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o), indent=1))

# ============================================================ 7. SCENARIO SIZING (assumption-driven)
pool = rfm[rfm.segment.isin(["At Risk", "Can't Lose Them"]) & (rfm.M >= 4)].customer_key
pl = ",".join(f"'{k}'" for k in pool)
fy1 = q(f"SELECT SUM(line_total) v FROM lines_all WHERE customer_key IN ({pl}) AND invoice_date BETWEEN '{FY1[0]}' AND '{FY1[1]}'").iloc[0, 0]
fy2 = q(f"SELECT SUM(line_total) v FROM lines_all WHERE customer_key IN ({pl}) AND invoice_date BETWEEN '{FY2[0]}' AND '{FY2[1]}'").iloc[0, 0]
rows = []
for name, react, keep, disc in [("Low", .10, .40, .10), ("Base", .15, .50, .10), ("High", .25, .60, .10)]:
    gain = fy1 * react * keep
    rows.append(dict(scenario=name, pool_customers=len(pool), pool_year1_net_spend=fy1, pool_year2_net_spend=fy2, reactivation_rate=react,
                     share_of_prior_spend_recovered=keep, discount_cost_rate=disc, incremental_net_revenue=gain, discount_cost=gain * disc, net_gain_after_discount=gain * (1 - disc)))
pd.DataFrame(rows).to_csv(OUT_TAB / "scenario_winback.csv", index=False)
print(pd.DataFrame(rows).round(0).to_string(index=False))
con.close()
