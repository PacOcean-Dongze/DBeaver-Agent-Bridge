# WorkBuddy 部署

请先[下载完整 ZIP](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/archive/refs/heads/main.zip)，全部解压，再打开 agents 下的 WorkBuddy 文件夹。仅复制 setup.cmd 无法安装。

1. 双击本目录的 **setup.cmd**。看到“14 个 MCP 工具 | 华东 170，华南 80”后关闭窗口。无需再运行 install.cmd 或 http.cmd。
2. 安装程序会合并 `%USERPROFILE%\.workbuddy\mcp.json`，并安装 `.workbuddy\skills\dbeaver-agent-bridge\SKILL.md`。已有其他 MCP 设置不变。
3. 从系统托盘完全退出 WorkBuddy，再打开并新建对话。在“专家·技能·连接器”中检查 dbeaver_bridge，如提示授权，请核对本机程序路径。
4. 如果版本没有自动加载该文件，打开“连接器 → 自定义连接器”，选择本机 stdio。打开 `%USERPROFILE%\.dbeaver-agent-bridge\mcp.json`，按界面要求导入 JSON 或填写 dbeaver_bridge 下的 command 和 args。参数依次是 -X、utf8 和 bridge.py 绝对路径。若版本不支持自定义连接器，请联系管理员。参考 [WorkBuddy 连接器](https://open.workbuddy.cn/docs/connector)。

## 验收

在新对话发送以下内容。

> 请实际调用 dbeaver_bridge 的 connections，接着用 query 查询 demo 库的 sales 表，按 region 汇总 amount。展示 SQL 和实际调用结果。

预期华东 170、华南 80。核对工具调用记录。若失败，运行根目录 check.cmd。自检通过但客户端没显示工具时，检查配置是否启用以及客户端策略。

## 换成自己的数据库

双击根目录 configure.cmd。以 MySQL 为例，可以按回车跳过 DBeaver 路径，选 1，输入别名 shop、主机、端口、库名、用户名和密码。使用只读账号时关闭写入，看到连接成功后回车退出。再发送「请用 dbeaver_bridge 的 catalog 列出 shop 中的表和视图」。详见[数据库配置](../../README.md)。
