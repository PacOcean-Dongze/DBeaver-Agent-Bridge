# 商业零售模拟库 · biz_report_demo

[下载独立 SQL 压缩包](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/raw/refs/heads/main/examples/biz_report/biz_report_demo.zip) · [核对数据](check.sql) · [查询练习](practice.sql)

适用于 MySQL 8.0.16 及以上版本，已在 MySQL 26.10 上通过独立实例导入测试。DBeaver 是客户端，还需要可用的 MySQL 服务器。脚本使用 MySQL 语法，不能直接导入 SQL Server、Oracle 或 SQLite。

## 先在 DBeaver 中运行

1. 单独下载上面的 ZIP 并解压。如果下载了整个仓库，请再解压 examples/biz_report/biz_report_demo.zip。得到 biz_report_demo.sql，约 14 MB。
2. 在 DBeaver 中连接自己的 MySQL 练习服务器。导入账号需要建库、建表、索引、外键、写入、建视图和查询等相应权限。建议使用新的编辑器会话和自动提交模式。
3. 用 SQL 编辑器打开解压后的文件，确认编码为 UTF-8，顶部数据源是目标 MySQL。脚本会新建 biz_report_demo。**若同名库已存在，停止执行**，改用空白测试实例，或在导入脚本、练习和校验 SQL 中统一替换成未使用的库名。
4. 执行整个 SQL 脚本（默认 Alt+X），设置遇错停止。不要只执行光标所在语句。脚本不删除旧库，DDL 会隐式提交。中途失败后不要忽略错误继续执行，换一个新库名重试。
5. 刷新数据库导航器，展开 biz_report_demo。执行 check.sql 检查各表行数、视图数和金额。打开 practice.sql 后可逐条用 Ctrl+Enter 执行。

## 再用智能体核对

从仓库根目录的 agents 文件夹选择对应客户端，运行其 setup.cmd。随后运行根目录 configure.cmd，选 1，别名填 retail，数据库名填 biz_report_demo，填写自己的 MySQL 主机、端口及只读账号。关闭写入，按回车结束。需要在 DBeaver 打开 SQL 时，在向导里填入 dbeaver.exe 路径。

> 请用 dbeaver_bridge 的 connections 确认 retail 可用，使用 catalog 和 describe 检查 v_daily_store_sales，然后实际调用 query 按大区汇总净销售额。区域按总额降序，区内每家门店按净销售额降序，展示 SQL 和结果。

## 核对基准

2024-01-01 至 2025-12-31，共 30 家门店。按已完成订单的 net_sales 统计，合计 **111,910,331.66 元**。不要重复累加每行展示的大区合计。

| 大区 | 门店数 | 净销售额（元） |
|---|---:|---:|
| 华东 | 9 | 48,693,120.02 |
| 华南 | 7 | 23,090,434.11 |
| 华北 | 6 | 18,450,822.48 |
| 华中 | 5 | 13,688,634.97 |
| 西南 | 3 | 7,987,320.08 |

## 内容与边界

20 张表共 274,722 行，含 100,000 行辅助序列、35,073 笔销售订单、105,236 行销售明细。数据为模拟数据。保留业务金额、关联键和重复电话分布，替换会员及员工姓名、联系电话与审计操作人，生日统一到当月 1 日。包含主外键、索引、生成列和 7 个使用调用者权限的视图，不含数据库用户、授权、触发器、事件、存储过程或本机连接配置。

视图包括 v_customer_rfm, v_daily_store_sales, v_inventory_alert, v_monthly_store_kpi, v_monthly_store_pnl, v_order_detail, v_product_sales_rank。

压缩包 SHA-256 为 7c689ba5bf21b53963d3bf278ea2df2c27d8c6f2be26296d0cf6bc76e88b1952。
