# Retail & E-commerce Performance - Capstone

**Track:** Retail and E-commerce Performance | **Dataset:** UCI *Online Retail II* | **Author:** Chala Wakshuma

**Live dashboard:** [Looker Studio report](https://datastudio.google.com/s/kVu4JE7gFjY) | **Run in browser:** see section 5

## 1. Business problem
A UK online giftware retailer has two years of transaction history that nobody has analysed properly. The Commercial Director must decide **how to allocate the next promotional campaign** (which customers, regions, product families and timing) and needs to know:

> **Which products and regions drive growth, which customers are most valuable and at risk, and where should the next promotion be targeted?**

The full brief (stakeholder, decision, five analytical questions, success measures) is in [`docs/01_project_brief.md`](docs/01_project_brief.md).

## 2. Key findings
| | Year 1 (Dec09-Nov10) | Year 2 (Dec10-Nov11) | Change |
|---|---|---|---|
| Net revenue | £9.16m | £9.29m | **+1.5%** (paired t-test p = 0.65: not significant) |
| Orders | 19,684 | 18,897 | -4.0% |
| Average order value | £474 | £501 | +5.7% |
| Return rate | 1.9% | 1.9% | flat |
| Guest (no customer ID) share of revenue | 11.4% | 14.9% | rising |

1. **Growth is flat, and autumn carries the year:** September-November is about 37% of annual revenue.
2. **Value is concentrated:** RFM shows 25% of customers ("Champions") generate 70% of spend; the top decile generates 63%.
3. **344 high-value customers are slipping away** (At Risk / Can't Lose Them): spend fell from **£951k to £179k**.
4. **Growth comes from specific ranges and markets:** Kitchen & dining (+£267k), Storage (+£127k), Seasonal (+£61k); France, Spain, Belgium and Australia. Candles & fragrance fell 25%. The UK (84% of revenue) is flat.
5. **Recommendation:** a targeted **win-back campaign launched before the Sep-Nov peak** (with a 20% hold-out group), not a blanket discount. Scenario net gain: **£34k / £64k / £128k** (low / base / high) - assumptions, not forecasts.

See [`reports/executive_summary.md`](reports/executive_summary.md) for the one-page summary with recommendations, impact and limitations.

## 3. Tools
Python 3.10+ (pandas, NumPy, SciPy, Matplotlib, openpyxl), SQLite (via `sqlite3` and `pd.read_sql`), Jupyter notebooks, pytest, Looker Studio (dashboard), Excel (stakeholder summary), PowerPoint (slides). Full list in [`requirements.txt`](requirements.txt).

## 4. Repository structure
```
README.md                      this file
requirements.txt               every library used (one per line)
run_all.py                     re-creates every number and chart
data/
  README.md                    source, licence, date accessed, download instructions, Ethics & Privacy Statement
  raw/  processed/             git-ignored (raw CSV 95 MB; retail.db is regenerated)
src/
  cleaning.py                  reusable audit_quality() and clean_retail() -> (clean tables, cleaning log)
  rfm.py  db.py  queries.py    RFM scoring, SQLite loader, SQL file loader
  step0_get_data.py            download / convert the raw data
  export_reports.py            builds reports/ (Excel, dashboard image, visual report) and dashboard/data/
  config.py  utils.py
notebooks/
  01_cleaning.ipynb            six-dimension audit, cleaning log, load to SQLite
  02_eda.ipynb                 univariate, time series, bivariate, RFM segmentation + charts
  run_in_colab.ipynb           one-click browser runner (Google Colab)
  03_analysis.ipynb            SQL via pd.read_sql, KPI scorecard + definitions, statistical tests, scenario
sql/
  queries.sql                  10 commented queries (JOIN, GROUP BY + HAVING, window functions)
reports/
  executive_summary.md/.pdf    1-2 pages: Big Idea, findings, recommendations, impact, limitations (+ .docx)
  slides.pdf  (slides.pptx)    10-slide deck with speaker notes
  stakeholder_summary.xlsx     filterable summary table + KPI, trend, segment and scenario sheets
  visual_report.pdf            charts report;  dashboard.png = dashboard layout
dashboard/data/                privacy-safe CSV data pack for Looker Studio
docs/                          project brief, data quality audit, analysis notes, dashboard build guide, presentation script
outputs/                       generated figures/ and tables/ (KPI scorecard, SQL results, test results)
tests/                         pytest tests for the cleaning function and SQL file
```

## 5. How to run
```bash
git clone https://github.com/Chala-prog/plp-capstone-retail-and-E-commerce-performance-chala-wakshuma
cd plp-capstone-retail-and-E-commerce-performance-chala-wakshuma
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py                                         # downloads data if absent, runs the 3 notebooks, builds reports/
pytest -q                                                 # unit tests
```
**In your browser (no installation):** [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Chala-prog/plp-capstone-retail-and-E-commerce-performance-chala-wakshuma/blob/main/notebooks/run_in_colab.ipynb) - or GitHub **Code > Codespaces > Create codespace**, then run the commands above in its terminal.

Or open the notebooks in order: `01_cleaning` -> `02_eda` -> `03_analysis`, then run `python src/export_reports.py`.
The raw file is >50 MB and not stored in Git; `run_all.py` fetches it (see [`data/README.md`](data/README.md)). Optional: `export RETAIL_SALT="..."` sets the pseudonymisation salt (otherwise a git-ignored `.salt` file is created); aggregate results do not depend on it.

## 6. Dashboard link
**Live Looker Studio dashboard: [open the dashboard](https://datastudio.google.com/s/kVu4JE7gFjY)**

The report has six KPI scorecards, a monthly net-revenue trend, breakdowns by product family, country and RFM segment, and filter controls (date range, country group, product family).

**Reconciling the dashboard with this repo:** each tile's expected value for each date range is in [`dashboard/data/expected_dashboard_values.csv`](dashboard/data/expected_dashboard_values.csv) and the troubleshooting table in the guide (set the date range explicitly: Year 2 = 1 Dec 2010 - 30 Nov 2011 shows net revenue £9,293,141, 18,897 orders, AOV £501.20). Note `fact_orders.order_value` is *gross*; net revenue comes from `fact_sales_month_country_family`.

Build steps, calculated fields and acceptance checks: [`docs/05_dashboard_build_guide.md`](docs/05_dashboard_build_guide.md). Data pack: `dashboard/data/` (aggregates only). Layout preview (static image): ![dashboard](reports/dashboard.png)

## 7. Data source, licence and date accessed
Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D - https://archive.ics.uci.edu/dataset/502/online+retail+ii.
**Licence:** CC BY 4.0. **Date accessed:** 7 December 2026. No generator was used. Ethics and privacy: [`data/README.md`](data/README.md).

## 8. Method notes and limitations
- **Trading years** are Dec-Nov so both comparison years are complete (Dec 2011 is partial). Revenue is merchandise only; returns are modelled; same-day order/cancellation pairs are netted (1,331 pairs); outliers are flagged, not deleted.
- **RFM:** Frequency = distinct invoices; Monetary = gross - returns; quintile scores; ten named segments.
- **Limitations:** 2009-2011 single-retailer data (method, not current sizing); 23% of lines have no customer ID; product families are inferred from keywords; 12 monthly pairs give low statistical power; RFM is descriptive; scenario figures are assumptions; the dashboard must be published from your own Google account.

## 9. Author details
**Chala Wakshuma** - Junior Data Analyst, Power Learn Project (PLP) Africa capstone, Retail and E-commerce Performance track.
GitHub: [@Chala-prog](https://github.com/Chala-prog) | LinkedIn: [linkedin.com/in/chala-wakshuma-a3b681184](https://www.linkedin.com/in/chala-wakshuma-a3b681184)

Code: MIT ([`LICENSE`](LICENSE)). Data: CC BY 4.0 (Chen, 2012).
