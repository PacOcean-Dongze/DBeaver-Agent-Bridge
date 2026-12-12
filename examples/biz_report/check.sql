-- MySQL | 每一行 actual_rows 应与 expected_rows 相同
SELECT 'dim_region' AS table_name, COUNT(*) AS actual_rows, 5 AS expected_rows FROM biz_report_demo.dim_region
UNION ALL
SELECT 'dim_store' AS table_name, COUNT(*) AS actual_rows, 30 AS expected_rows FROM biz_report_demo.dim_store
UNION ALL
SELECT 'dim_category' AS table_name, COUNT(*) AS actual_rows, 30 AS expected_rows FROM biz_report_demo.dim_category
UNION ALL
SELECT 'dim_department' AS table_name, COUNT(*) AS actual_rows, 8 AS expected_rows FROM biz_report_demo.dim_department
UNION ALL
SELECT 'dim_supplier' AS table_name, COUNT(*) AS actual_rows, 20 AS expected_rows FROM biz_report_demo.dim_supplier
UNION ALL
SELECT 'dim_product' AS table_name, COUNT(*) AS actual_rows, 300 AS expected_rows FROM biz_report_demo.dim_product
UNION ALL
SELECT 'dim_employee' AS table_name, COUNT(*) AS actual_rows, 210 AS expected_rows FROM biz_report_demo.dim_employee
UNION ALL
SELECT 'dim_customer' AS table_name, COUNT(*) AS actual_rows, 5000 AS expected_rows FROM biz_report_demo.dim_customer
UNION ALL
SELECT 'dim_date' AS table_name, COUNT(*) AS actual_rows, 1461 AS expected_rows FROM biz_report_demo.dim_date
UNION ALL
SELECT 'fact_sales_order' AS table_name, COUNT(*) AS actual_rows, 35073 AS expected_rows FROM biz_report_demo.fact_sales_order
UNION ALL
SELECT 'fact_sales_order_item' AS table_name, COUNT(*) AS actual_rows, 105236 AS expected_rows FROM biz_report_demo.fact_sales_order_item
UNION ALL
SELECT 'fact_sales_return' AS table_name, COUNT(*) AS actual_rows, 740 AS expected_rows FROM biz_report_demo.fact_sales_return
UNION ALL
SELECT 'fact_sales_target' AS table_name, COUNT(*) AS actual_rows, 692 AS expected_rows FROM biz_report_demo.fact_sales_target
UNION ALL
SELECT 'fact_expense' AS table_name, COUNT(*) AS actual_rows, 2912 AS expected_rows FROM biz_report_demo.fact_expense
UNION ALL
SELECT 'fact_inventory' AS table_name, COUNT(*) AS actual_rows, 8323 AS expected_rows FROM biz_report_demo.fact_inventory
UNION ALL
SELECT 'fact_purchase_order' AS table_name, COUNT(*) AS actual_rows, 2076 AS expected_rows FROM biz_report_demo.fact_purchase_order
UNION ALL
SELECT 'fact_purchase_order_item' AS table_name, COUNT(*) AS actual_rows, 12586 AS expected_rows FROM biz_report_demo.fact_purchase_order_item
UNION ALL
SELECT 'util_digit' AS table_name, COUNT(*) AS actual_rows, 10 AS expected_rows FROM biz_report_demo.util_digit
UNION ALL
SELECT 'util_seq' AS table_name, COUNT(*) AS actual_rows, 100000 AS expected_rows FROM biz_report_demo.util_seq
UNION ALL
SELECT 'sys_audit_log' AS table_name, COUNT(*) AS actual_rows, 10 AS expected_rows FROM biz_report_demo.sys_audit_log;

SELECT COUNT(*) AS view_count
FROM information_schema.views
WHERE table_schema = 'biz_report_demo';

SELECT MIN(order_date) AS first_day, MAX(order_date) AS last_day,
       COUNT(DISTINCT store_id) AS stores, SUM(net_sales) AS net_sales
FROM biz_report_demo.v_daily_store_sales;
