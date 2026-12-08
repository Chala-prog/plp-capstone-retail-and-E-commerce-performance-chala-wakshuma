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
