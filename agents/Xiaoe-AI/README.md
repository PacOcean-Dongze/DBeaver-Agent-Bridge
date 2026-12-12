# Xiaoe-AI 部署

请先[下载完整 ZIP](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/archive/refs/heads/main.zip)，全部解压，再打开 agents 下的 Xiaoe-AI 文件夹。仅复制 setup.cmd 无法安装。

双击本目录 setup.cmd，只安装本机服务和导出配置。尚未确认 [泛微 Xiaoe.AI](https://xiaoe.ai/) 各租户是否开放自定义工具，不会修改其客户端设置。

- 如果支持本机 stdio，手动导入 %USERPROFILE%\.dbeaver-agent-bridge\mcp.json 的命令和参数。
- 如果支持本机 Streamable HTTP 和自定义请求头，双击根目录 http.cmd，保留窗口，填写窗口中的地址和 Authorization 头。勿分享令牌。
- 如果只有云端或平台后端能发起连接，请由管理员配置受控的服务端部署。无法从云端直接使用本机 127.0.0.1。若支持导入 Skill，可另行导入仓库 skills 目录。

## 验收

在新对话发送以下内容。

> 请实际调用 dbeaver_bridge 的 connections，接着用 query 查询 demo 库的 sales 表，按 region 汇总 amount。展示 SQL 和实际调用结果。

预期华东 170、华南 80。核对工具调用记录。若失败，运行根目录 check.cmd。自检通过但客户端没显示工具时，检查配置是否启用以及客户端策略。

## 换成自己的数据库

双击根目录 configure.cmd。以 MySQL 为例，可以按回车跳过 DBeaver 路径，选 1，输入别名 shop、主机、端口、库名、用户名和密码。使用只读账号时关闭写入，看到连接成功后回车退出。再发送「请用 dbeaver_bridge 的 catalog 列出 shop 中的表和视图」。详见[数据库配置](../../README.md)。
