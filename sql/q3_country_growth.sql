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
