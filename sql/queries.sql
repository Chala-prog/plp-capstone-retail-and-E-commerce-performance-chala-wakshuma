-- Q1: Monthly net revenue, month-over-month change, and moving average.
-- Techniques: CTE, LAG and windowed AVG.
WITH monthly AS (
    SELECT year_month, SUM(line_total) AS net_revenue
    FROM lines_all
    GROUP BY year_month
)
SELECT year_month,
       ROUND(net_revenue, 2) AS net_revenue,
       ROUND(LAG(net_revenue) OVER (ORDER BY year_month), 2) AS previous_month,
       ROUND(AVG(net_revenue) OVER (
           ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS moving_average_3_months
FROM monthly
ORDER BY year_month;

-- Q2: Top merchandise products by net revenue.
-- JOIN product descriptions because lines_all stores the stock code only.
SELECT l.stock_code, p.description, l.product_family,
       ROUND(SUM(l.line_total), 2) AS net_revenue
FROM lines_all AS l
JOIN products AS p ON p.stock_code = l.stock_code
WHERE l.product_family IS NOT NULL
GROUP BY l.stock_code, p.description, l.product_family
ORDER BY net_revenue DESC
LIMIT 15;

-- Q3: Trading-year country growth; require at least ten identified customers.
-- Technique: GROUP BY with HAVING.
SELECT country,
       COUNT(DISTINCT customer_key) AS identified_customers,
       SUM(CASE WHEN invoice_date BETWEEN '2009-12-01' AND '2010-11-30'
                THEN line_total ELSE 0 END) AS year_1_net_revenue,
       SUM(CASE WHEN invoice_date BETWEEN '2010-12-01' AND '2011-11-30'
                THEN line_total ELSE 0 END) AS year_2_net_revenue
FROM lines_all
WHERE customer_key IS NOT NULL
GROUP BY country
HAVING COUNT(DISTINCT customer_key) >= 10
ORDER BY year_2_net_revenue DESC;

-- Q4: Registered customer count and net sales by RFM segment.
-- Technique: JOIN and GROUP BY.
SELECT r.segment,
       COUNT(DISTINCT r.customer_key) AS customers,
       ROUND(SUM(l.line_total), 2) AS net_revenue,
       ROUND(AVG(r.recency_days), 1) AS average_recency_days
FROM rfm AS r
JOIN lines_all AS l ON l.customer_key = r.customer_key
GROUP BY r.segment
ORDER BY net_revenue DESC;

-- Q5: Rank product families by change between the two complete trading years.
WITH family_sales AS (
    SELECT product_family,
           SUM(CASE WHEN invoice_date BETWEEN '2009-12-01' AND '2010-11-30'
                    THEN line_total ELSE 0 END) AS year_1_net_revenue,
           SUM(CASE WHEN invoice_date BETWEEN '2010-12-01' AND '2011-11-30'
                    THEN line_total ELSE 0 END) AS year_2_net_revenue
    FROM lines_all
    GROUP BY product_family
)
SELECT product_family,
       ROUND(year_1_net_revenue, 2) AS year_1_net_revenue,
       ROUND(year_2_net_revenue, 2) AS year_2_net_revenue,
       ROUND(year_2_net_revenue - year_1_net_revenue, 2) AS change_gbp
FROM family_sales
ORDER BY change_gbp DESC;

-- Q6: Which high-value lapsed customers are valid promotion targets?
-- Technique: JOIN, GROUP BY, HAVING and small-cell protection.
WITH latest_customer_country AS (
    SELECT customer_key, country
    FROM (
        SELECT customer_key, country,
               ROW_NUMBER() OVER (
                   PARTITION BY customer_key ORDER BY invoice_date DESC
               ) AS latest_invoice
        FROM invoices
        WHERE customer_key IS NOT NULL
    )
    WHERE latest_invoice = 1
)
SELECT r.segment, i.country,
       COUNT(DISTINCT r.customer_key) AS customers,
       ROUND(SUM(r.monetary), 2) AS historical_net_spend
FROM rfm AS r
JOIN latest_customer_country AS i ON i.customer_key = r.customer_key
WHERE r.segment IN ('At Risk', "Can't Lose Them")
  AND r.M >= 4
GROUP BY r.segment, i.country
HAVING COUNT(DISTINCT r.customer_key) >= 10
ORDER BY historical_net_spend DESC;
