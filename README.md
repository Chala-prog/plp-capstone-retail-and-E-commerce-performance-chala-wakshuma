# Retail & E-commerce Performance - Capstone

**Track:** Retail and E-commerce Performance | **Author:** [Chala Wakshuma](https://github.com/Chala-prog) | **Dataset:** UCI *Online Retail II*

## Business problem

The Commercial Director must allocate limited promotion spend between retaining
valuable customers, reactivating lapsed buyers, and growing product or regional
sales. The analysis asks which products and regions drive growth, which
customers are valuable or at risk, and where the next promotion should be
targeted.

**Decision:** prioritize a measured, targeted win-back before the autumn peak
instead of launching an untargeted blanket discount.

## Key findings

Revenue is nearly flat (+1.5%, paired-test p = 0.65) and concentrated in
repeat customers; **342 high-value customers have lapsed (£941k in year 1 to
£184k in year 2)**. September–November contribute about 37% of annual sales. The
recommendation is a controlled win-back campaign before that peak, not a blanket
discount.
| | Year 1 (Dec09-Nov10) | Year 2 (Dec10-Nov11) | Change |
|---|---|---|---|
| Net revenue | £9.16m | £9.29m | +1.5% (not significant) |
| Orders | 19,684 | 18,897 | -4.0% |
| Average order value | £474 | £501 | +5.7% |
| Return rate | 1.9% | 1.9% | flat |
| Guest share of revenue | 11.4% | 14.9% | rising |

Full KPI definitions: `outputs/tables/kpi_scorecard.csv`.

## Dataset (source, licence, date accessed)
- **Online Retail II** - Chen, D. (2012). UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D - https://archive.ics.uci.edu/dataset/502/online+retail+ii
- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0). **Date accessed:** 8 December 2026.
- **Copy used:** the Kaggle-hosted CSV of the same dataset (https://www.kaggle.com/code/johnmantios/online-retail-ii-rfm-clustering-analysis/input), checked identical across three uploads (MD5 b976b68a99a7131a981e285753b68bb6, 1,067,371 rows, 8 columns).
- 1,067,371 invoice lines from a UK online giftware retailer, 1 Dec 2009 - 9 Dec 2011. No generator was used.

## How to run and reproduce
```bash
git clone https://github.com/Chala-prog/plp-capstone-retail-and-E-commerce-performance-chala-wakshuma
cd plp-capstone-retail-and-E-commerce-performance-chala-wakshuma
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py            # downloads data if absent, then steps 1-5 (about 1-3 minutes)
pytest -q                    # unit tests for the cleaning function
jupyter notebook             # open notebooks/01_cleaning.ipynb, 02_eda.ipynb, or 03_analysis.ipynb
```
On Windows, activate the environment with `.venv\Scripts\activate`. Optional:
set `RETAIL_SALT` to a private value to reuse the pseudonymisation salt;
otherwise a random `.salt` file is created and git-ignored. Aggregate results
do not depend on the salt.

## Tools

Python, pandas, NumPy, SciPy, Matplotlib, SQLite, Jupyter, and Excel/OpenPyXL
are used for cleaning, analysis, visualisation, and reporting. The dashboard
data pack is designed for Looker Studio.

## Where each task is delivered
| Phase / task | Deliverable |
|---|---|
| 1. Ask - project brief | `docs/01_project_brief.md` |
| 2. Prepare - source, licence, grain, fields, ethics & privacy (Sec. 3.23) | `docs/02_data_and_ethics.md` |
| 3. Process - six-dimension audit, reusable cleaning function + log, SQLite | `src/cleaning.py` (`audit_quality`, `clean_retail`), `src/step1_audit_clean_load.py`, `notebooks/01_cleaning.ipynb`, `docs/03_data_quality_audit.md`, `outputs/tables/cleaning_log.csv`, `data/processed/retail.db` (generated) |
| 4. Analyse (SQL) - 10 queries incl. JOIN, GROUP BY + HAVING, window functions | `sql/q1...q10.sql`, `src/step3_sql_analysis.py`, `outputs/tables/sql/` |
| 4. Analyse (Python) - EDA, KPI scorecard, statistical tests, RFM | `src/step2_rfm.py`, `src/step4_eda_kpi_stats.py`, `notebooks/02_eda.ipynb`, `notebooks/03_analysis.ipynb`, `outputs/figures/`, `outputs/tables/`, `docs/04_analysis_notes.md` |
| 5. Share - dashboard (Looker Studio) | `dashboard/data/` (privacy-safe data pack), [`reports/dashboard.png`](reports/dashboard.png), `docs/05_dashboard_build_guide.md` |
| 5. Share - Excel summary | [`reports/stakeholder_summary.xlsx`](reports/stakeholder_summary.xlsx) (filterable tables and scenario assumptions) |
| 5. Share - executive summary | [`reports/executive_summary.md`](reports/executive_summary.md) |
| 6. Act - presentation + live code | [`reports/slides.pdf`](reports/slides.pdf) (10 slides), `presentation/retail_capstone_presentation.pptx`, `docs/07_presentation_script.md`, `notebooks/` |

**Dashboard link:** [View the dashboard preview](https://github.com/Chala-prog/plp-capstone-retail-and-E-commerce-performance-chala-wakshuma/blob/main/reports/dashboard.png). A public Looker Studio URL is not configured; follow `docs/05_dashboard_build_guide.md` to publish the data pack from your account.

## Repository structure
```
src/            config.py, cleaning.py (reusable), utils.py, step0..step5 pipeline scripts
sql/            queries.sql plus q1..q10 analysis queries
tests/          pytest unit tests for clean_retail / audit_quality
notebooks/      01_cleaning.ipynb, 02_eda.ipynb, 03_analysis.ipynb, live walkthrough
outputs/        figures/ (11 PNGs), tables/ (KPI, audit, log, SQL results, tests), excel/
dashboard/      data/ (3 CSVs for Looker Studio), dashboard_preview.png
reports/        executive_summary.md, dashboard.png, slides.pdf, stakeholder_summary.xlsx
docs/           brief, data & ethics, audit, analysis notes, dashboard guide, exec summary, presentation script
presentation/   deck (.pptx) + build script
data/           raw/ and processed/ are git-ignored (see data/README.md)
```

## Key analytical decisions
- **Trading years** are Dec-Nov so both comparison years are complete (Dec 2011 is partial).
- **Merchandise only:** postage, fees, manual and voucher lines are separated; returns are modelled, not dropped.
- **Reversals netted:** an order and its cancellation (same customer, product and quantity, <= 24h) are removed as data-entry corrections (1,331 pairs).
- **RFM:** Frequency = distinct invoices; Monetary = gross - returns; quintile scores 1-5; ten named segments. Outliers are flagged, not deleted.
- **Statistics:** paired t-test (+ Wilcoxon) for growth, Mann-Whitney for skewed order values, chi-square for lapse by region - each with effect size and interpretation.

## Privacy
Customer ID is replaced by a salted HMAC-SHA256 pseudonym inside `clean_retail()`; raw IDs never reach the database or any export. Published outputs are aggregates; countries with < 10 customers are pooled. See `docs/02_data_and_ethics.md`. **Do not commit `data/raw/`, `data/processed/` or `.salt`** (git-ignored).

## Limitations
2009-2011 single-retailer data (method, not current sizing); 23% of lines lack a customer ID; product families are inferred from keywords; 12 monthly pairs give low statistical power; RFM is descriptive; scenario figures are assumptions; the Looker Studio report must be built in your own Google account (guide provided).

## Licence
Code: MIT (`LICENSE`). Data: CC BY 4.0 (Chen, 2012).

## Author details

**Chala Wakshuma** — Junior Data Analyst, Retail and E-commerce Performance
capstone. [GitHub profile](https://github.com/Chala-prog).
