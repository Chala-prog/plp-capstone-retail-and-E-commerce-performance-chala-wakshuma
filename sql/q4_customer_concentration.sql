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
