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
