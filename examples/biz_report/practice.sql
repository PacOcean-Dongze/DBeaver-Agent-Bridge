-- 练习 1 | 大区净销售额降序
SELECT region_name, COUNT(DISTINCT store_id) AS stores, SUM(net_sales) AS turnover
FROM biz_report_demo.v_daily_store_sales
GROUP BY region_name
ORDER BY turnover DESC;

-- 练习 2 | 大区按合计降序，同一区内的门店按营业额降序
WITH sales AS (
    SELECT region_name, store_id, store_name, SUM(net_sales) AS turnover
    FROM biz_report_demo.v_daily_store_sales
    GROUP BY region_name, store_id, store_name
)
SELECT region_name, store_name, turnover,
       ROW_NUMBER() OVER (PARTITION BY region_name ORDER BY turnover DESC, store_id) AS region_rank,
       SUM(turnover) OVER (PARTITION BY region_name) AS region_total
FROM sales
ORDER BY region_total DESC, region_name, region_rank;

-- 练习 3 | 2025 年各月门店营业额前三名
WITH monthly AS (
    SELECT ym, store_id, store_name, SUM(net_sales) AS turnover
    FROM biz_report_demo.v_daily_store_sales
    WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'
    GROUP BY ym, store_id, store_name
), ranked AS (
    SELECT monthly.*, ROW_NUMBER() OVER (PARTITION BY ym ORDER BY turnover DESC, store_id) AS month_rank
    FROM monthly
)
SELECT ym, month_rank, store_name, turnover FROM ranked
WHERE month_rank <= 3 ORDER BY ym, month_rank;
