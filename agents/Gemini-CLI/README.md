# Gemini-CLI 部署

请先[下载完整 ZIP](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/archive/refs/heads/main.zip)，全部解压，再打开 agents 下的 Gemini-CLI 文件夹。仅复制 setup.cmd 无法安装。

双击本目录 setup.cmd，向导会合并 ~/.gemini/settings.json 并放置 ~/.gemini/skills/dbeaver-agent-bridge/SKILL.md。重启 Gemini CLI，输入 /mcp 确认 dbeaver_bridge 可用。请使用安装了 Gemini CLI 的本机终端。Gemini 网页版无法读取本机配置。参考 [Gemini CLI MCP](https://geminicli.com/docs/tools/mcp-server/)。

## 验收

在新对话发送以下内容。

> 请实际调用 dbeaver_bridge 的 connections，接着用 query 查询 demo 库的 sales 表，按 region 汇总 amount。展示 SQL 和实际调用结果。

预期华东 170、华南 80。核对工具调用记录。若失败，运行根目录 check.cmd。自检通过但客户端没显示工具时，检查配置是否启用以及客户端策略。

## 换成自己的数据库

双击根目录 configure.cmd。以 MySQL 为例，可以按回车跳过 DBeaver 路径，选 1，输入别名 shop、主机、端口、库名、用户名和密码。使用只读账号时关闭写入，看到连接成功后回车退出。再发送「请用 dbeaver_bridge 的 catalog 列出 shop 中的表和视图」。详见[数据库配置](../../README.md)。
