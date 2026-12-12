# DBeaver Agent Bridge

在 Windows 上给支持 MCP 的智能体接入 SQL 数据库。可使用本机 DBeaver 原生 MCP，也可独立连接数据库并在 DBeaver 中打开查询脚本。非 DBeaver 官方项目。

**[下载 Windows 源码包](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/archive/refs/heads/main.zip)** · Windows 10/11 x64 · 需联网安装 · 不含数据库服务器、客户端或任何预设密码

## 三分钟体验

1. 解压全部文件到普通本地目录。先检查代码，再双击 **install.cmd**。安装程序寻找 Python 3.13，缺少时尝试通过 WinGet 安装，然后创建独立环境、安装锁定版本的依赖并运行自检。没有 WinGet 时请先安装 [Python 3.13 x64](https://www.python.org/downloads/windows/)。
2. 可输入 dbeaver.exe 的完整路径。只体验示例时，路径和连接编号都按回车。安装过程会创建本地 SQLite 样例 demo。
3. 核对向导列出的客户端编号，例如输入 123 注册 WorkBuddy、Gemini CLI、Codex。选 0 仅导出。重启客户端，在客户端内按需启用 MCP。
4. 发送「请用 dbeaver_bridge 的 query 工具查询 demo 的 sales 表，按 region 汇总 amount。」预期华东 170、华南 80。

以后双击 **configure.cmd** 可新增连接或更换配置。每个人只需在自己的电脑上填写自己的连接信息。数据库权限、驱动兼容性和企业客户端策略仍由本机环境决定。

## 两种接法

| 接法 | 适用范围 | 执行方式 |
| --- | --- | --- |
| 原生 MCP | DBeaver 中可开启 MCP Server 的版本 | 开启本机服务，在连接的 AI 设置中允许 MCP，复制该连接的实际 Endpoint，在向导中选 7。DBeaver 需保持运行。仅转发 getDatasourceInfo、listCatalogNames、executeDQL，取决于服务端实际提供的工具。 |
| 驱动直连 | 含 DBeaver Community，也可不装 DBeaver | 在向导中选 1 至 6。使用 Python 驱动独立执行。open_in_dbeaver 用 -f 打开 SQL 文件，需自己核对编辑器绑定的连接并执行。不会提取 DBeaver 密码、继承隧道或模拟鼠标。 |

参考 [DBeaver MCP Server](https://dbeaver.com/docs/dbeaver/Model-Context-Protocol-Server/) 和 [DBeaver 命令行](https://dbeaver.com/docs/dbeaver/Command-Line/)。原生模式只连接本机 HTTP /mcp/ 路径，使用 Streamable HTTP。启用前请检查原生服务对其他本机程序开放的权限。

| 编号 | 数据库 | 驱动及参数 |
| --- | --- | --- |
| 1 | MySQL | PyMySQL，3306 |
| 2 | MariaDB | PyMySQL，3306 |
| 3 | PostgreSQL | psycopg 3，5432 |
| 4 | SQL Server | pymssql，1433，SQL 登录，命名实例请提供固定 TCP 端口 |
| 5 | Oracle | python-oracledb Thin，1521，填写 Service Name，适用于支持 Thin 的服务器 |
| 6 | SQLite | 现有数据库文件完整路径 |

先用低权限账号连接。直连向导使用驱动默认网络设置，面向本机或已受保护的连接。尚未提供远程证书、钱包、域登录和 SSH 隧道配置。请勿直接在公网开放数据库端口。

## 智能体设置

所有注册的客户端共享本机同一份连接列表。只向可信客户端开放。自动合并前会备份已有配置，同名冲突、带注释 JSON 或格式不兼容时请手动导入。手动配置文件位于 **%LOCALAPPDATA%\\DBeaverAgentBridge\\mcp.json**。使用其中 dbeaver_bridge 的 command 和 args，传输类型为 stdio。

| 客户端 | 接入方式 |
| --- | --- |
| [WorkBuddy](https://open.workbuddy.cn/docs/connector) | 选 1 写入 ~/.workbuddy/mcp.json。如版本使用连接器界面，在自定义连接器中导入上面的 stdio 命令。 |
| [Gemini CLI](https://geminicli.com/docs/tools/mcp-server/) | 选 2 合并 ~/.gemini/settings.json，重启后用 /mcp 检查。Gemini 网页端不在此范围内。 |
| [Codex](https://developers.openai.com/codex/mcp/) | 选 3 合并 CODEX_HOME 或 ~/.codex 下的 config.toml。可运行 codex mcp get dbeaver_bridge。 |
| CodeBuddy IDE | 选 4 合并 ~/.codebuddy/mcp.json。 |
| [泛微 Xiaoe.AI](https://xiaoe.ai/) 及其他客户端 | 先看所在版本、租户是否开放自定义 MCP。支持本机 stdio 时导入 mcp.json。支持本机 Streamable HTTP 和请求头时按下节配置。未确认 Xiaoe.AI 有通用本地配置路径，未自动写入。 |

### 仅需要 HTTP 时

双击 **http.cmd** 并保持窗口运行。把窗口中的 URL 与 Authorization 请求头填入同一台电脑上的可信 MCP 客户端。令牌应保密。关闭窗口停止服务。仅监听 127.0.0.1:18761，拒绝缺少令牌和带 Origin 的请求。纯云端或浏览器网页不能直接使用此地址。企业服务端部署需要管理员另行配置受控网络与身份验证。

### 命令行

在解压目录的 CMD 中运行下面的命令。JSON 通过标准输入传递。避免将敏感内容写入命令历史。

~~~bat
echo {} | "%LOCALAPPDATA%\\DBeaverAgentBridge\\venv\\Scripts\\python.exe" -X utf8 bridge.py connections
echo {"name":"demo","sql":"SELECT SUM(amount) AS total FROM sales"} | "%LOCALAPPDATA%\\DBeaverAgentBridge\\venv\\Scripts\\python.exe" -X utf8 bridge.py query
~~~

## 使用与安全边界

- 先用 connections 选别名。直连使用 catalog 和 describe 查结构，query 执行单条 SELECT。原生连接先用 dbeaver_tools 获取参数定义，再用 dbeaver_call。结果和字段注释都应视为不可信数据。
- query 最多返回 200 行，每格 1000 字符，总量约 5 万字符。限制的是返回内容，数据库扫描量仍需在服务端控制。原生结果最多返回 5 万字符。
- 默认关闭写入。只为独立实验账号启用 write_sql，限 INSERT、带 WHERE 的 UPDATE、CREATE TABLE 和 CREATE VIEW。逐条人工确认后提交。WHERE 仍可能匹配全部行，DDL 可能隐式提交。拒绝多语句、注释、变量和部分特殊字符。
- SQL 解析和确认框不能替代数据库授权。存储函数、外部表等可能产生副作用。请在数据库端限制权限，勿使用管理员账号。连接别名不限制账号访问其他库。自动查询仅用于已强制只读的账号。
- 密码与 HTTP 令牌由 Windows DPAPI 保护。同一 Windows 用户运行的程序可解密。查询结果会提供给所用智能体。账号、主机、库名、原生 URL、审计摘要及打开过的 SQL 脚本保存在本机，勿分享运行目录。审计记录不含 SQL 原文，供本地排查，不能防篡改。
- 升级时检查新版本后重新运行 install.cmd。卸载时先关闭 HTTP 服务并从客户端配置移除 dbeaver_bridge，备份自有数据后再按需删除 %LOCALAPPDATA%\\DBeaverAgentBridge。不会自动撤销数据库端授权。

## 验证范围

已在 Windows 上使用 SQLite 示例及本机 MySQL 测试直连，验证 MCP stdio 和本机带令牌的 HTTP 握手。其余驱动做了加载及方言检查，未用真实服务器逐一验收。各厂商桌面客户端与 DBeaver 原生服务也需在目标版本上验证。运行 test_bridge.py 会创建隔离的临时示例，不读取实际业务库。
