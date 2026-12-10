# Phase 5 - Share: Looker Studio dashboard build guide (Lab 4.7)

> **Published report:** https://datastudio.google.com/reporting/2f39a5a0-4813-4f05-99b2-9ae0490305d0
>
> A Looker Studio report lives in your Google account, so it cannot be committed to GitHub as a file. This guide plus the data pack reproduces it in about 30 minutes. `reports/dashboard.png` shows the target layout. **After building, paste your report's public view link into `README.md`.**

## 1. Data sources (all privacy-safe aggregates in `dashboard/data/`)
Upload the three CSVs to Google Sheets (File > Import) or use Looker Studio's *File Upload* connector, then *Add data*:

| Data source | Grain | Use |
|---|---|---|
| `fact_sales_month_country_family.csv` | month x country group x product family | Revenue, returns, trend, family & country breakdowns |
| `fact_orders.csv` | one row per order (no invoice no., no customer key) | Orders, AOV, segment mix |
| `rfm_segment_summary.csv` | RFM segment | Segment table and actions |

Field types: `month_start` = Date (YYYY-MM-DD) -> *Year Month*; money fields = Currency (GBP); `orders` = Number.

## 2. Calculated fields
| Name | Formula |
|---|---|
| Net revenue (sales source) | `SUM(gross_revenue) - SUM(returns_value)` (or use the `net_revenue` column) |
| Return rate | `SUM(returns_value) / SUM(gross_revenue)` |
| Orders | `SUM(orders)` (orders source) |
| Average order value | `SUM(order_value) / SUM(orders)` |
| Customer status | `CASE WHEN segment IN ("At Risk","Can't Lose Them") THEN "Slipping" ELSE "Other" END` |

## 3. Page layout (Week 4 design principles applied)
1. **One question per page; headline titles say the insight** ("Revenue is flat; autumn carries the year").
2. **Top-left first (F-pattern):** filter bar across the top, then a row of 6 scorecards, then trend, then breakdowns.
3. **Colour with purpose:** navy = normal, teal = good, orange = risk/decline; same colours on every chart; grey for context. No rainbow palettes, no 3-D, no pie charts.
4. **Maximise data-ink:** light gridlines, no chart borders, direct labels where possible, consistent number formats (£k / £m).
5. **Comparison is built in:** scorecards show change vs previous period.

| Zone | Component | Config |
|---|---|---|
| Filters | **Date range control** (default Dec 2010 - Nov 2011), **Drop-down: country_group**, **Drop-down: product_family** | Apply to all charts of the sales source |
| Scorecards (6) | Net revenue, Orders, Average order value, Units per order, Guest share of revenue, Return rate | Date comparison: *Previous period*; show % change |
| **Trend** | Time series: `month_start` x Net revenue | Add 3-month moving average via *Trendline*; note Dec-2011 is partial |
| **Breakdown 1** | Bar: Net revenue change by `product_family` | Compare date range; sort by change |
| **Breakdown 2** | Bar: net revenue by `country_group` (top 10, UK shown separately) | |
| **Breakdown 3** | Bar: % spend by RFM `segment` (orange for At Risk / Can't Lose Them) | From `rfm_segment_summary` |
| Action table | Segment, customers, spend, recommended action | Conditional formatting on at-risk rows |

> *Active customers* and *repeat-customer rate* are deliberately **not** dashboard tiles: they need a customer key, which the privacy-safe data pack does not contain. They are reported in the Excel `KPI Scorecard` sheet.

## 4. Acceptance checks (dashboard must match the scripts)
With the date range set to **1 Dec 2010 - 30 Nov 2011** and no other filters:
- Net revenue = **£9,293,141**; with Dec 2009 - Nov 2010 = **£9,156,156** (YoY +1.5%).
- Orders = **18,897**; Average order value = **£501**.
- Return rate = **1.9%**; Units per order = **272.5**; Guest share of revenue = **14.9%**.
- Segment table: Champions 1,470 customers, 70.5% of spend.
If any figure differs, check the date range and that no filter is applied.

## 5. Sharing
*Share > Manage access*: "Anyone with the link can view". Do **not** connect any customer-level data: the pack contains none by design (see `02_data_and_ethics.md`).
