-- title: Calendar seasonality - gross revenue by calendar month (trading year 2)
-- question: When should promotions run?
-- technique: GROUP BY on date parts, window share, rank
WITH m AS (SELECT substr(invoice_date,6,2) AS cal_month, SUM(line_total) AS rev FROM sales_lines
           WHERE invoice_date BETWEEN '2010-12-01' AND '2011-11-30' GROUP BY cal_month)
SELECT cal_month, ROUND(rev,0) AS gross_revenue_y2, ROUND(100.0*rev/SUM(rev) OVER (),1) AS pct_of_year,
       RANK() OVER (ORDER BY rev DESC) AS rank_in_year
FROM m ORDER BY cal_month;
