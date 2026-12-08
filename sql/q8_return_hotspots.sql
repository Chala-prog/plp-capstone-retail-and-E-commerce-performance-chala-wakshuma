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
