# Codex 部署

请先[下载完整 ZIP](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/archive/refs/heads/main.zip)，全部解压，再打开 agents 下的 Codex 文件夹。仅复制 setup.cmd 无法安装。

双击本目录 setup.cmd。安装程序将 dbeaver_bridge 合并到 CODEX_HOME 下的 config.toml，未设置时使用 ~/.codex。Skill 在相同目录的 skills 下。完全重启 Codex 并新建本地会话。使用 CLI 时可执行 `codex mcp get dbeaver_bridge` 查看命令。原来的 local_mysql 如果存在会保留。参考 [Codex MCP](https://developers.openai.com/codex/mcp/)。

## 验收

在新对话发送以下内容。

> 请实际调用 dbeaver_bridge 的 connections，接着用 query 查询 demo 库的 sales 表，按 region 汇总 amount。展示 SQL 和实际调用结果。

预期华东 170、华南 80。核对工具调用记录。若失败，运行根目录 check.cmd。自检通过但客户端没显示工具时，检查配置是否启用以及客户端策略。

## 换成自己的数据库

双击根目录 configure.cmd。以 MySQL 为例，可以按回车跳过 DBeaver 路径，选 1，输入别名 shop、主机、端口、库名、用户名和密码。使用只读账号时关闭写入，看到连接成功后回车退出。再发送「请用 dbeaver_bridge 的 catalog 列出 shop 中的表和视图」。详见[数据库配置](../../README.md)。
