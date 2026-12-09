# Phase 6 - Act: Presentation plan (10 min + 5 min Q&A)

Deck: `reports/slides.pptx` / `reports/slides.pdf` (10 slides; speaker notes in the .pptx). Live code: `notebooks/01_cleaning.ipynb`, `02_eda.ipynb`, `03_analysis.ipynb`.

## Run sheet
| Time | Slide | Say (key lines) |
|---|---|---|
| 0:00-0:30 | 1 Title | "A retailer wants to know who drives growth, who is slipping away, and where to aim the next promotion. Short answer: revenue is flat, value is concentrated, and 344 valuable customers have gone quiet." |
| 0:30-1:15 | 2 Decision | "The Director must choose between protecting the core and buying new growth. Three numbers: flat growth, 70% of spend from 25% of customers, and £951k down to £179k for the lapsing group." |
| 1:15-2:15 | 3 Data trust | "Before insight, trust: 1.07m rows, every one accounted for. A naive analysis would report an 80,995-unit sale and a 95%-return product; they are an order and its cancellation 12 minutes apart. Customer IDs are pseudonymised before storage." |
| 2:15-3:30 | 4 Growth | "Two complete trading years, Dec-Nov. +1.5%, p = 0.65, confidence interval spans zero: flat. Orders down 4%, order value up 5.7%. Autumn is 37% of the year, so timing matters." |
| 3:30-4:30 | 5 Mix and regions | "Growth: Kitchen & dining, Storage, Seasonal. Candles & fragrance fell 25%. UK is flat; France, Spain, Belgium are credible pilots; Australia/Japan/Norway are too small to bet on." |
| 4:30-5:45 | 6 Customers | "RFM: recency, frequency as distinct invoices, monetary net of returns. Champions are 25% of customers and 70% of spend. The decision group is At Risk plus Can't Lose Them with high spend: 344 customers." |
| 5:45-6:45 | 7 Recommendations | "Win back before the autumn peak with a hold-out group; protect Champions without discounts; weight the mix; fix the guest-checkout leak." |
| 6:45-7:00 | 8 Impact and limits | "£34k-£128k, base £64k: assumptions, not forecasts; the real prize is protecting £0.77m of lapsed annual spend." |
| 7:00-10:00 | 9 Live code | See below. |
| 10:00-15:00 | 10 Q&A | See prepared answers. |

## Live code walk-through (3 min) - open the three notebooks (outputs are saved)
1. **(0:00-0:50) Process - `01_cleaning`.** Show the audit table: six dimensions, counts per check. Show `clean_retail()` returning `tables` and `log`; point at step 7 (reversal netting) and step 12 (reconciliation = 1,067,371).
2. **(0:50-1:50) SQL - `03_analysis`.** Show `q1_monthly_trend` in `sql/queries.sql`: `LAG` for month-on-month growth, moving average window. Then `q3_country_growth`, run via `pd.read_sql`: `GROUP BY ... HAVING COUNT(DISTINCT customer_key) >= 10` with a JOIN of two CTEs.
3. **(1:50-2:30) RFM - `02_eda`.** Segment table, then the 344-customer pool filter (`segment in (...) & M >= 4`).
4. **(2:30-3:00) Statistics - `03_analysis`.** Print T1: p = 0.65, CI includes zero -> "flat, not growth". Close on the dashboard preview image.
*Fallback:* the notebook is saved with outputs; if the kernel fails, scroll the saved outputs.

## Prepared answers for the panel
- **Why not remove outliers (as the reference RFM notebook does)?** The IQR deletion removes exactly the high-value customers the question is about. I flag extreme quantities instead and report medians.
- **Is the growth significant?** No. Paired t-test p = 0.65 (Wilcoxon p = 0.68), CI -£43k to +£66k per month. With 12 pairs the test is under-powered: it excludes large growth, not small.
- **Why distinct invoices for Frequency?** One basket with 40 lines is one visit. Counting lines (as the reference notebook does) rewards basket size, not loyalty.
- **How do you protect privacy?** Salted HMAC-SHA256 pseudonyms, raw ID dropped inside the cleaning function, aggregates only, countries with < 10 customers pooled, no customer key or invoice number in any published file.
- **How reliable is the £64k?** It is a scenario: reactivation 15%, 50% of prior spend, 10% discount. The real measurement is the hold-out test. Margin is not in the data.
- **What would you do with more time/data?** Add margin and marketing cost; replace keyword families with the retailer's category tree; build a churn model (survival or BG/NBD) rather than descriptive RFM.
- **Why 2009-2011 data?** It is the dataset specified for the track; method and structural findings transfer, absolute numbers do not.
- **Why 'Other' families at ~10% of revenue?** Keyword rules cannot classify every product name; flagged as a limitation.
