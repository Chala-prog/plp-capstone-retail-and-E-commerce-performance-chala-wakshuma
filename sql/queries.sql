-- =============================================================================
-- sql/queries.sql  |  Retail & E-commerce Performance (UCI Online Retail II)
-- Database: data/processed/retail.db (SQLite >= 3.25, built by notebooks/01_cleaning.ipynb)
-- Tables: sales_lines, return_lines, service_lines, products, invoices, customers, rfm; view lines_all
-- Each query starts with a marker line '-- @query <name>' so notebooks/03_analysis.ipynb can run it
-- with pd.read_sql via src/queries.py. Every query documents its business question and technique.
-- Required techniques: JOIN (q2,q3,q5,q6,q8,q10) | GROUP BY ... HAVING (q3,q8,q10) | window functions (q1,q2,q4,q6,q7,q9)
-- =============================================================================

-- @query q1_monthly_trend
-- title: Monthly net revenue with MoM growth and 3-month moving average
-- question: How has revenue trended, and which months drive the year? (Section 4.8 time-series view)
-- technique: CTE + window functions (LAG, AVG OVER)
WITH monthly AS (
  SELECT year_month,
         ROUND(SUM(CASE WHEN line_type='sale'   THEN line_total ELSE 0 END),0) AS gross_revenue,
         ROUND(-SUM(CASE WHEN line_type='return' THEN line_total ELSE 0 END),0) AS returns_value,
         ROUND(SUM(line_total),0) AS net_revenue
  FROM lines_all GROUP BY year_month)
SELECT year_month, gross_revenue, returns_value, net_revenue,
       ROUND(100.0*(net_revenue - LAG(net_revenue) OVER w) / LAG(net_revenue) OVER w, 1) AS mom_growth_pct,
       ROUND(AVG(net_revenue) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),0) AS ma3_net_revenue,
       CASE WHEN year_month = '2011-12' THEN 'partial (to 9 Dec)' ELSE 'full' END AS month_status
FROM monthly
WINDOW w AS (ORDER BY year_month)
ORDER BY year_month;

-- @query q2_top_products_pareto
-- title: Top 15 products by net revenue with cumulative share (Pareto)
-- question: Which products drive revenue, and how concentrated is the range?
-- technique: JOIN (sales -> products), GROUP BY, window SUM OVER and RANK
WITH prod AS (
  SELECT p.stock_code, p.description, p.product_family,
         ROUND(SUM(l.line_total),0) AS net_revenue, SUM(l.quantity) AS net_units
  FROM lines_all l JOIN products p ON p.stock_code = l.stock_code
  GROUP BY p.stock_code, p.description, p.product_family)
SELECT RANK() OVER (ORDER BY net_revenue DESC) AS rnk, stock_code, description, product_family, net_revenue, net_units,
       ROUND(100.0*net_revenue/SUM(net_revenue) OVER (),2) AS pct_of_total,
       ROUND(100.0*SUM(net_revenue) OVER (ORDER BY net_revenue DESC)/SUM(net_revenue) OVER (),2) AS cumulative_pct
FROM prod ORDER BY net_revenue DESC LIMIT 15;

-- @query q3_country_growth
-- title: Country growth, year 1 vs year 2 (countries with >= 10 customers)
-- question: Which regions drive growth? (Trading years: Dec-Nov, both complete)
-- technique: GROUP BY with HAVING, conditional aggregation, JOIN of two CTEs
WITH base AS (
  SELECT country,
         SUM(CASE WHEN invoice_date BETWEEN '2009-12-01' AND '2010-11-30' THEN line_total END) AS rev_y1,
         SUM(CASE WHEN invoice_date BETWEEN '2010-12-01' AND '2011-11-30' THEN line_total END) AS rev_y2
  FROM lines_all GROUP BY country),
elig AS (
  SELECT country, COUNT(DISTINCT customer_key) AS customers
  FROM sales_lines WHERE customer_key IS NOT NULL
  GROUP BY country HAVING COUNT(DISTINCT customer_key) >= 10)
SELECT b.country, e.customers, ROUND(b.rev_y1,0) AS net_rev_y1, ROUND(b.rev_y2,0) AS net_rev_y2,
       ROUND(b.rev_y2 - b.rev_y1,0) AS abs_change,
       ROUND(100.0*(b.rev_y2 - b.rev_y1)/b.rev_y1,1) AS growth_pct
FROM base b JOIN elig e ON e.country = b.country
ORDER BY abs_change DESC;

-- @query q4_customer_concentration
-- title: Customer value deciles and revenue concentration
-- question: How concentrated is revenue among registered customers?
-- technique: window NTILE + cumulative SUM
WITH cust AS (SELECT customer_key, SUM(line_total) AS net_spend FROM lines_all
              WHERE customer_key IS NOT NULL GROUP BY customer_key),
dec AS (SELECT customer_key, net_spend, NTILE(10) OVER (ORDER BY net_spend DESC) AS decile FROM cust)
SELECT decile, COUNT(*) AS customers, ROUND(SUM(net_spend),0) AS net_spend,
       ROUND(100.0*SUM(net_spend)/SUM(SUM(net_spend)) OVER (),1) AS pct_of_spend,
       ROUND(100.0*SUM(SUM(net_spend)) OVER (ORDER BY decile)/SUM(SUM(net_spend)) OVER (),1) AS cumulative_pct
FROM dec GROUP BY decile ORDER BY decile;

-- @query q5_cohort_retention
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

-- @query q6_rfm_segment_value
-- title: Value and size of each RFM segment, by trading year
-- question: Which customers are most valuable and which are at risk?
-- technique: JOIN (rfm x lines_all), GROUP BY, window share-of-total
SELECT r.segment, COUNT(DISTINCT r.customer_key) AS customers,
       ROUND(SUM(l.line_total),0) AS net_revenue,
       ROUND(SUM(CASE WHEN l.invoice_date >= '2010-12-01' AND l.invoice_date <= '2011-11-30' THEN l.line_total ELSE 0 END),0) AS net_rev_y2,
       ROUND(100.0*SUM(l.line_total)/SUM(SUM(l.line_total)) OVER (),1) AS pct_of_registered_revenue,
       ROUND(SUM(l.line_total)/COUNT(DISTINCT r.customer_key),0) AS revenue_per_customer
FROM rfm r JOIN lines_all l ON l.customer_key = r.customer_key
GROUP BY r.segment ORDER BY net_revenue DESC;

-- @query q7_family_growth
-- title: Product-family growth, year 1 vs year 2, with share of mix
-- question: Which product families drive growth?
-- technique: conditional aggregation + window share
WITH f AS (
  SELECT product_family,
         SUM(CASE WHEN invoice_date BETWEEN '2009-12-01' AND '2010-11-30' THEN line_total END) AS y1,
         SUM(CASE WHEN invoice_date BETWEEN '2010-12-01' AND '2011-11-30' THEN line_total END) AS y2
  FROM lines_all GROUP BY product_family)
SELECT product_family, ROUND(y1,0) AS net_rev_y1, ROUND(y2,0) AS net_rev_y2,
       ROUND(100.0*(y2-y1)/y1,1) AS growth_pct, ROUND(y2-y1,0) AS abs_change,
       ROUND(100.0*y2/SUM(y2) OVER (),1) AS mix_pct_y2
FROM f ORDER BY abs_change DESC;

-- @query q8_return_hotspots
-- title: Return hotspots - products with >= 500 units sold and a return rate above 8%
-- question: Where is revenue leaking through returns?
-- technique: JOIN of two aggregates, GROUP BY ... HAVING
WITH s AS (SELECT stock_code, SUM(quantity) AS units_sold, SUM(line_total) AS sales_value FROM sales_lines GROUP BY stock_code),
     r AS (SELECT stock_code, -SUM(quantity) AS units_returned, -SUM(line_total) AS returned_value FROM return_lines GROUP BY stock_code)
SELECT p.stock_code, p.description, p.product_family, s.units_sold, r.units_returned,
       ROUND(100.0*r.units_returned/s.units_sold,1) AS return_rate_pct, ROUND(r.returned_value,0) AS returned_value
FROM s JOIN r USING(stock_code) JOIN products p USING(stock_code)
GROUP BY p.stock_code HAVING s.units_sold >= 500 AND 100.0*r.units_returned/s.units_sold > 8
ORDER BY returned_value DESC LIMIT 15;

-- @query q9_seasonality
-- title: Calendar seasonality - gross revenue by calendar month (trading year 2)
-- question: When should promotions run?
-- technique: GROUP BY on date parts, window share, rank
WITH m AS (SELECT substr(invoice_date,6,2) AS cal_month, SUM(line_total) AS rev FROM sales_lines
           WHERE invoice_date BETWEEN '2010-12-01' AND '2011-11-30' GROUP BY cal_month)
SELECT cal_month, ROUND(rev,0) AS gross_revenue_y2, ROUND(100.0*rev/SUM(rev) OVER (),1) AS pct_of_year,
       RANK() OVER (ORDER BY rev DESC) AS rank_in_year
FROM m ORDER BY cal_month;

-- @query q10_promotion_targets
-- title: Win-back pool - high-value customers who are slipping
-- question: Where should the next promotion be targeted?
-- technique: JOIN rfm to country (via invoices), GROUP BY segment x region, HAVING min cell size
WITH cust_country AS (SELECT customer_key, CASE WHEN MAX(country)='United Kingdom' THEN 'United Kingdom' ELSE 'International' END AS region
                      FROM invoices WHERE customer_key IS NOT NULL GROUP BY customer_key)
SELECT r.segment, c.region, COUNT(*) AS customers, ROUND(SUM(r.monetary),0) AS historic_net_spend,
       ROUND(AVG(r.monetary),0) AS avg_spend, ROUND(AVG(r.recency_days),0) AS avg_days_since_last_order
FROM rfm r JOIN cust_country c USING(customer_key)
WHERE r.segment IN ('At Risk',"Can't Lose Them") AND r.M >= 4
GROUP BY r.segment, c.region HAVING COUNT(*) >= 10
ORDER BY historic_net_spend DESC;
