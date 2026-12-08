-- title: Acquisition cohorts - 90-day repeat-purchase rate
-- question: Are newer cohorts as loyal as the original base? (fixed 90-day window so every cohort has the same time to repeat)
-- technique: CTEs, self-JOIN on invoices, conditional aggregation; cohorts with < 90 days of history excluded
WITH firsts AS (SELECT customer_key, MIN(invoice_date) AS first_dt FROM invoices WHERE customer_key IS NOT NULL GROUP BY customer_key),
repeat90 AS (SELECT DISTINCT f.customer_key FROM firsts f JOIN invoices i ON i.customer_key = f.customer_key
             WHERE julianday(i.invoice_date) - julianday(f.first_dt) BETWEEN 1 AND 90)
SELECT substr(f.first_dt,1,4) || '-Q' || ((CAST(substr(f.first_dt,6,2) AS INT)+2)/3) AS cohort_quarter,
       COUNT(*) AS customers,
       ROUND(100.0*SUM(CASE WHEN r.customer_key IS NOT NULL THEN 1 ELSE 0 END)/COUNT(*),1) AS repeat_within_90d_pct
FROM firsts f LEFT JOIN repeat90 r USING(customer_key)
WHERE f.first_dt <= '2011-09-10'
GROUP BY cohort_quarter ORDER BY cohort_quarter;
