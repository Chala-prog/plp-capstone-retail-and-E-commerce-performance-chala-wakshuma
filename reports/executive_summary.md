# Executive Summary: Retail & E-commerce Performance

**For:** Commercial Director  **From:** Chala Wakshuma, Junior Data Analyst  **Data:** UK online retailer, Dec 2009 - Dec 2011 (1.07m invoice lines, 5,851 registered customers)

## Big Idea
**Revenue is flat, and it rests on a small core of customers - 344 of the most valuable have gone quiet.** Year-on-year net revenue grew only 1.5% (£9.16m to £9.29m), a change we cannot statistically distinguish from zero. The next promotion should be a **targeted win-back, launched before the September-November peak**, not another blanket discount.

## Key findings
1. **Growth is not real yet.** +1.5% net revenue; orders fell 4.0%, but average order value rose 5.7% (£474 to £501). Paired test on 12 matched months: p = 0.65, 95% CI for the monthly change -£43k to +£66k.
2. **Autumn carries the year.** September-November delivers about 37% of annual revenue (November alone 15%); January-April is the trough.
3. **Value is highly concentrated.** The 1,470 "Champions" (25% of customers) generate 70% of spend; the top 10% of customers generate 63%.
4. **High-value customers are slipping.** 344 customers in the "At Risk" and "Can't Lose Them" RFM segments spent **£951k in year 1 but only £179k in year 2**. The 67 UK "Can't Lose Them" accounts averaged £6.8k each.
5. **Growth comes from specific ranges and export markets.** Kitchen & dining (+£267k), Storage (+£127k) and Seasonal (+£61k) grew 11-13%; **Candles & fragrance fell £172k (-25%)**. The UK (84% of revenue) was flat (-0.5%); France (+£64k, +58%), Spain and Belgium (+56-77%) grew from small bases. International orders are about 40% larger at the median (£422 vs £299, p < 0.001).
6. **Returns are not the problem** (1.9% of sales value). Guest checkouts, which cannot be targeted, rose from 11.4% to 14.9% of revenue.

## Recommendations
1. **Run a win-back campaign in late August/early September** for the 344 lapsing high-value customers: personal account-manager contact for the 67 UK "Can't Lose Them" accounts; an offer-led email for the 250 UK and 26 international "At Risk" customers. Keep a **20% hold-out group** to measure true uplift.
2. **Protect Champions without discounting them.** They already buy often (median 10 orders); give early access to autumn ranges, not price cuts.
3. **Weight autumn promotion toward growing ranges and markets:** Kitchen & dining, Storage and Seasonal; pilot France, Spain and Belgium (each 20+ customers). Treat Australia, Japan and Norway (10-15 customers) as opportunistic.
4. **Fix two leaks:** investigate the Candles & fragrance decline before promoting it; add an account-creation incentive at checkout so guest buyers become targetable.

## Business impact
Reactivating 10% / 15% / 25% of the pool at 40% / 50% / 60% of its former spend, after a 10% discount, yields a **net gain of about £34k / £64k / £128k** (0.4% / 0.7% / 1.4% of net revenue) - a **base case of £64k**. Success test: >= 15% of the pool reactivated within 90 days versus the hold-out. The larger prize is *protecting* the £0.77m of annual spend that has already lapsed from this group. Figures are assumptions in an editable workbook, not forecasts.

## Limitations
- **Age and scope:** one retailer, 2009-2011; use for method and structure, not today's sizing. Margin and marketing cost are not in the data.
- **Missing customer IDs:** 23% of lines (about 13% of revenue) are guest purchases and are excluded from customer analysis.
- **Inferred product families:** the source has no category field; families are keyword rules (about 10% of revenue unclassified).
- **Statistics:** 12 monthly pairs give low power; the test rules out large growth, not small. Percent growth for small countries is volatile. RFM describes past behaviour; it does not predict.
- **Not causal:** results are observational; only a hold-out campaign can prove uplift. Dec 2011 is partial and excluded from comparisons.
- **Data treatment:** exact duplicates (3.2%) removed; same-day order/cancel pairs netted; prices assumed ex-VAT.

*All numbers reproduce with `python run_all.py`. Customer IDs are pseudonymised; no individual-level data are published.*

*Live dashboard: https://datastudio.google.com/reporting/2f39a5a0-4813-4f05-99b2-9ae0490305d0*
