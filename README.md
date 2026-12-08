# Retail & E-commerce Performance - Capstone

**Track:** Retail and E-commerce Performance | **Author:** Chala Wakshuma | **Dataset:** UCI *Online Retail II*

> **Question:** Which products and regions drive growth, which customers are most valuable and at risk, and where should the next promotion be targeted?
>
> **Answer in one line:** Revenue is flat (+1.5%, p = 0.65) and rests on a concentrated core (25% of customers = 70% of spend); **344 high-value customers have lapsed (£951k -> £179k a year)**, so the next promotion should be a targeted win-back launched before the Sep-Nov peak (~37% of annual sales), not a blanket discount.

## Headline results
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
- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0). **Date accessed:** 7 December 2026.
- **Copy used:** the Kaggle-hosted CSV of the same dataset (https://www.kaggle.com/code/johnmantios/online-retail-ii-rfm-clustering-analysis/input), checked identical across three uploads (MD5 b976b68a99a7131a981e285753b68bb6, 1,067,371 rows, 8 columns).
- 1,067,371 invoice lines from a UK online giftware retailer, 1 Dec 2009 - 9 Dec 2011. No generator was used.

## How to reproduce (another analyst can re-create every number and chart)
```bash
git clone https://github.com/Chala-prog/plp-capstone-retail-and-E-commerce-performance-chala-wakshuma
cd plp-capstone-retail-and-E-commerce-performance-chala-wakshuma
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py            # downloads data if absent, then steps 1-5 (about 1-3 minutes)
pytest -q                    # unit tests for the cleaning function
jupyter notebook notebooks/retail_analysis_walkthrough.ipynb
```
Optional: `export RETAIL_SALT="your-secret"` to control the pseudonymisation salt (otherwise a random `.salt` file is created and git-ignored). Aggregates do not depend on the salt.

## Where each task is delivered
| Phase / task | Deliverable |
|---|---|
| 1. Ask - project brief | `docs/01_project_brief.md` |
| 2. Prepare - source, licence, grain, fields, ethics & privacy (Sec. 3.23) | `docs/02_data_and_ethics.md` |
| 3. Process - six-dimension audit, reusable cleaning function + log, SQLite | `src/cleaning.py` (`audit_quality`, `clean_retail`), `src/step1_audit_clean_load.py`, `docs/03_data_quality_audit.md`, `outputs/tables/cleaning_log.csv`, `data/processed/retail.db` (generated) |
| 4. Analyse (SQL) - 10 queries incl. JOIN, GROUP BY + HAVING, window functions | `sql/q1...q10.sql`, `src/step3_sql_analysis.py`, `outputs/tables/sql/` |
| 4. Analyse (Python) - EDA, KPI scorecard, statistical tests, RFM | `src/step2_rfm.py`, `src/step4_eda_kpi_stats.py`, `outputs/figures/`, `outputs/tables/`, `docs/04_analysis_notes.md` |
| 5. Share - dashboard (Looker Studio) | `dashboard/data/` (privacy-safe data pack), `dashboard/dashboard_preview.png`, `docs/05_dashboard_build_guide.md` - **Live link: _add your Looker Studio public link here_** |
| 5. Share - Excel summary | `outputs/excel/retail_summary_for_stakeholders.xlsx` (formulas live; editable scenario assumptions) |
| 5. Share - executive summary (2 pages) | `docs/06_executive_summary.md` / `.docx` / `.pdf` |
| 6. Act - presentation + live code | `presentation/retail_capstone_presentation.pptx`, `docs/07_presentation_script.md`, `notebooks/retail_analysis_walkthrough.ipynb` |

## Repository layout
```
src/            config.py, cleaning.py (reusable), utils.py, step0..step5 pipeline scripts
sql/            q1..q10 analysis queries (documented with question + technique)
tests/          pytest unit tests for clean_retail / audit_quality
notebooks/      walk-through notebook for the live demo
outputs/        figures/ (11 PNGs), tables/ (KPI, audit, log, SQL results, tests), excel/
dashboard/      data/ (3 CSVs for Looker Studio), dashboard_preview.png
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
