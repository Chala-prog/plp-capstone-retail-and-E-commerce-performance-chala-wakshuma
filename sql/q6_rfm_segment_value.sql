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
