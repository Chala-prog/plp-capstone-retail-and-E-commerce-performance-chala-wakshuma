# Phase 5 - Share: Looker Studio dashboard build guide (Lab 4.7)

> **Published report:** https://datastudio.google.com/s/kVu4JE7gFjY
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

## 4. Acceptance checks: what every tile must show
Set the **date range control** explicitly (Looker Studio defaults to *Auto date range* or *Last 28 days*, which shows different numbers), remove all other filters, and compare with the column for your range. The same values are in `dashboard/data/expected_dashboard_values.csv`, computed from the exact CSVs you upload.

| Tile | Data source + field | Year 1 (Dec 2009 - Nov 2010) | Year 2 (Dec 2010 - Nov 2011) | All data (1 Dec 2009 - 9 Dec 2011) |
|---|---|---|---|---|
| **Net revenue** | `fact_sales_month_country_family`: SUM(net_revenue) | £9,156,156 | £9,293,141 | £18,889,697 |
| **Gross revenue** | `fact_sales_month_country_family`: SUM(gross_revenue) | £9,338,040 | £9,471,427 | £19,254,950 |
| **Returns value** | `fact_sales_month_country_family`: SUM(returns_value) | £181,884 | £178,286 | £365,253 |
| **Return rate (%)** | `fact_sales_month_country_family`: SUM(returns_value)/SUM(gross_revenue) | 1.95% | 1.88% | 1.90% |
| **Orders** | `fact_orders`: SUM(orders) | 19,684 | 18,897 | 39,393 |
| **Average order value** | `fact_orders`: SUM(order_value)/SUM(orders) | £474.4 | £501.2 | £488.8 |
| **Units per order** | `fact_orders`: SUM(units)/SUM(orders) | 284.1 | 272.5 | 278.6 |
| **Guest share of revenue (%)** | `fact_orders`: SUM(order_value) where segment = Guest / SUM(order_value) | 11.4% | 14.9% | 13.4% |

**Segment table** (`rfm_segment_summary`, all data): Champions 1,470 customers = 70.5% of spend; 5,851 customers in total.

### If your numbers differ - the usual causes
| Symptom | Cause | Fix |
|---|---|---|
| Net revenue shows **£9,471,427** (Y2) or £9,338,040 (Y1) | Tile built from `fact_orders.order_value`, which is **gross** (sales only, no returns) | Build Net revenue from `fact_sales_month_country_family` using `net_revenue` (or `SUM(gross_revenue) - SUM(returns_value)`) |
| Everything is about double (Orders 39,393; net £18.9m) | Date range covers the whole file, not one trading year | Set the date range to 1 Dec 2010 - 30 Nov 2011 (or Y1 range) |
| Numbers are much smaller / odd | Looker default range (*Last 28 days* / *Auto*) applied to 2009-2011 data | Set a fixed custom range; the data are 2009-2011 |
| Net revenue is a tiny number (e.g. £10) or a count | Aggregation is **Average**, **Count** or **None**, not **Sum** | In the data source editor set money, units and `orders` fields to **Sum** |
| Orders do not match | Counting rows in the wrong source, or a `country_group` / `product_family` filter is active | Use `SUM(orders)` from `fact_orders`; clear filters and any report-level filter |
| Date control has no effect, or Y1 and Y2 look identical | `month_start` / `invoice_date` imported as **Text** | Change the field type to **Date** (YYYY-MM-DD) |
| Return rate or AOV is a sum of percentages | Using a pre-calculated ratio field instead of a ratio of sums | Create calculated fields: `SUM(returns_value)/SUM(gross_revenue)` and `SUM(order_value)/SUM(orders)` |
| Values look rounded (£9.3M vs £9,293,141) | Compact-number display | Chart style > Number format: turn **Compact numbers** off |
| Totals of two charts disagree | A blended or second data source is used in one of them | Keep each tile on the single source listed in the table |
| Old values | Old CSVs uploaded before the final run | Re-upload the CSVs from `dashboard/data/` after running `python run_all.py` |

**Quick diagnosis:** put the Net revenue tile next to a table of `month_start` x `SUM(net_revenue)` and compare with `outputs/tables/sql/q1_monthly_trend.csv`. If two or three months match exactly and the rest do not, it is the date range or a filter; if all months are off by the same ratio, it is the data source or aggregation.

## 5. Sharing
*Share > Manage access*: "Anyone with the link can view". Do **not** connect any customer-level data: the pack contains none by design (see `02_data_and_ethics.md`).
