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
