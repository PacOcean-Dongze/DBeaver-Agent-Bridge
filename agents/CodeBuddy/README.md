# CodeBuddy 部署

请先[下载完整 ZIP](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/archive/refs/heads/main.zip)，全部解压，再打开 agents 下的 CodeBuddy 文件夹。仅复制 setup.cmd 无法安装。

双击本目录 setup.cmd，安装程序合并 ~/.codebuddy/mcp.json。重启 CodeBuddy IDE，在 MCP 设置中启用 dbeaver_bridge。若当前版本需要手动添加，按 [CodeBuddy IDE MCP 文档](https://www.workbuddy.cn/docs/ide/User-guide/MCP) 导入 %USERPROFILE%\.dbeaver-agent-bridge\mcp.json。可选 Skill 在仓库 skills 目录，未自动安装。

## 验收

在新对话发送以下内容。

> 请实际调用 dbeaver_bridge 的 connections，接着用 query 查询 demo 库的 sales 表，按 region 汇总 amount。展示 SQL 和实际调用结果。

预期华东 170、华南 80。核对工具调用记录。若失败，运行根目录 check.cmd。自检通过但客户端没显示工具时，检查配置是否启用以及客户端策略。

## 换成自己的数据库

双击根目录 configure.cmd。以 MySQL 为例，可以按回车跳过 DBeaver 路径，选 1，输入别名 shop、主机、端口、库名、用户名和密码。使用只读账号时关闭写入，看到连接成功后回车退出。再发送「请用 dbeaver_bridge 的 catalog 列出 shop 中的表和视图」。详见[数据库配置](../../README.md)。
