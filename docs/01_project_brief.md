# Phase 1 - Ask: Project Brief

| | |
|---|---|
| **Project** | Retail & E-commerce Performance - sales, product mix, customer behaviour and value segmentation |
| **Analyst** | Chala Wakshuma (junior data analyst) |
| **Dataset** | UCI *Online Retail II* (UK online giftware retailer, 1 Dec 2009 - 9 Dec 2011) |
| **Status** | Complete - see `README.md` for how to reproduce |

## 1. Stakeholder
**Commercial / Trading Director** of a UK-based online retailer of giftware and home products whose customers are largely trade (wholesale) buyers plus consumers. The Director owns the promotional calendar and budget and reports to the board on revenue growth.

*Secondary audiences:* the CRM / marketing manager (who executes campaigns) and the merchandising lead (who owns the range).

## 2. Business problem and question
Revenue is reported monthly but nobody has analysed the transaction history properly. The Director needs to know whether the business is really growing, who is driving it, and who is quietly leaving.

> **Business question:** *Which products and regions drive growth, which customers are most valuable and at risk, and where should the next promotion be targeted?*

## 3. Decision this analysis informs
**How to allocate the next promotional campaign** - which customer segment(s), which regions, which product families, and what timing - and whether to spend on *acquiring growth* or *protecting the existing base*.

## 4. Analytical questions
| # | Question | Method (where) | Output |
|---|---|---|---|
| Q1 | How has net revenue trended, and is year-on-year growth statistically real? | Time-series view (Section 4.8): monthly trend, MoM, 3-month moving average, YoY on two complete trading years; paired test | SQL `q1`, Fig 02-03, test T1 |
| Q2 | Which product families and countries drive growth (or decline)? | Conditional aggregation Y1 vs Y2; GROUP BY ... HAVING (>= 10 customers) | SQL `q3`, `q7`, Fig 10-11 |
| Q3 | How concentrated is customer value, and which RFM segments hold it? | RFM segmentation (Section 5.8); NTILE deciles | SQL `q4`, `q6`, Fig 08-09 |
| Q4 | Which high-value customers are lapsing, and how much spend is at stake? | RFM x Monetary score; Y1 vs Y2 spend of the lapsing pool | SQL `q10`, scenario table |
| Q5 | When and where should the next promotion run? | Seasonality (calendar-month share), weekday x hour heat map, region test | SQL `q9`, Fig 04, tests T2-T3 |

## 5. How success will be measured
**Analytical (is the work trustworthy?)**
- 100% of raw rows reconciled in the cleaning log (nothing silently dropped) - asserted in code and unit-tested.
- Every KPI has a written definition; every number in the summary, dashboard and workbook traces to a script (`run_all.py` re-creates all).
- At least one statistical test per major claim, with effect size and a plain-English interpretation.

**Business (is it useful?)**
- The Director can name the target list (size, segment, region), the timing and a £ range for the expected gain after reading the one-page summary.
- Post-campaign success criteria (to be tracked by the retailer): reactivation of **>= 15%** of the win-back pool within 90 days; net gain after discount **>= £64k** (base case); measured against a **20% hold-out** group.

## 6. Scope and assumptions
- In scope: merchandise sales, returns, customer and product behaviour. Out of scope: margin/cost (not in data), marketing spend, web traffic.
- Trading years are Dec-Nov so both are complete 12-month windows; Dec 2011 is partial and excluded from growth comparisons.
- Revenue excludes postage, fees and manual adjustments; prices assumed ex-VAT.
