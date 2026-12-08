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
