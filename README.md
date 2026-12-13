# DBeaver Agent Bridge

在 Windows 上给支持 MCP 的智能体接入 SQL 数据库。可使用本机 DBeaver 原生 MCP，也可独立连接数据库并在 DBeaver 中打开查询脚本。非 DBeaver 官方项目。

**[下载 Windows 源码包](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/archive/refs/heads/main.zip)** · Windows 10/11 x64 · 需联网安装 · 不含数据库服务器、客户端或任何预设密码

## 直接在 WorkBuddy、Codex 或 Gemini CLI 切换数据库

> 使用 dbeaver_bridge 列出 MySQL 连接可访问的数据库，切换到 world，列出表并用 city 查询人口最多的十座城市。只查询，不写入。

这里的 MySQL 是本机连接别名，world 是同一服务器上的数据库名。先调用 connections 核对别名。仅切库无需运行 configure.cmd。新服务器、新账号或新密码请用 configure.cmd 在本机配置，不要把密码发给智能体。

| 工具 | 示例参数 | 结果 |
|---|---|---|
| list_databases | `{"name":"MySQL"}` | 列出可发现的库，每页 200 个，支持 offset |
| test_connection | `{"name":"MySQL","database":"world"}` | 用现有登录实际连接并核对库名 |
| switch_database | `{"name":"MySQL","database":"world"}` | 成功后返回 MySQL/world，原配置保持不变 |
| current_database | `{}` | 核对本进程选择，或传 name 验证明确目标 |
| add_connection | `{"name":"MySQL","database":"world","alias":"world_read"}` | 本机 stdio 验证后保存只读别名，复制本机加密凭据与确认规则，原账号换密码后需更新副本 |
| sync_connections | `{"name":"MySQL"}` | 重读本机连接配置，传 name 时同时刷新库清单 |

把返回的 name 原样用于 catalog、describe、query。例如 `{"name":"MySQL/world","sql":"SELECT Name, Population FROM city ORDER BY Population DESC LIMIT 10"}`。切回原库时调用 switch_database 并仅传 name 为 MySQL。保留已有 SQL 审批。临时跨库目标只读，write_sql 仍须指定已开启写入的原始别名。切换默认库不会限制账号已有权限。

MySQL、MariaDB、PostgreSQL、SQL Server 可切换同一服务器的库。Oracle、SQLite 列出 schema，切服务或文件请使用其他已配置别名。复杂库名使用配置向导。DBeaver 原生模式继续用 dbeaver_tools 和 dbeaver_call。本功能不会修改 DBeaver 编辑器的连接或同步密码到其他应用。

stdio 可临时用 @current，重启后清空。多个对话可能复用一个进程，建议始终传明确目标。HTTP 服务仅使用明确目标，不共享当前库，也不能用 add_connection。

已有用户请下载新版，完整解压并重新运行对应客户端的 setup.cmd，然后重启客户端。单纯切库无需重装。

## 想用真实规模的模拟数据练习？

[下载 MySQL 模拟库](https://github.com/PacOcean-Dongze/DBeaver-Agent-Bridge/raw/refs/heads/main/examples/biz_report/biz_report_demo.zip) · [DBeaver 导入教程和三组 SQL 练习](examples/biz_report/README.md)

解压后在 DBeaver 的 MySQL 连接中执行整个 biz_report_demo.sql。它会新建 biz_report_demo，含 20 张表、7 个视图和 30 家门店的销售数据。若同名库已存在，请先换新库名。只体验 SQLite 示例时可跳过此步。

## 先选一个客户端

下载上方 ZIP，右键 **全部解压**，再打开对应目录双击 **setup.cmd**。不要在压缩包内运行。第一次需要联网，已有 Python 3.13 x64 时会直接使用，否则尝试 WinGet。缺少 WinGet 时可先从 [Python 官网](https://www.python.org/downloads/windows/) 安装 3.13 x64。

| 客户端 | 独立安装入口 | 教程 |
| --- | --- | --- |
| WorkBuddy | `agents\WorkBuddy\setup.cmd` | [安装、验收与排错](agents/WorkBuddy/README.md) |
| Codex | agents\Codex\setup.cmd | [Codex](agents/Codex/README.md) |
| Gemini CLI | agents\Gemini-CLI\setup.cmd | [Gemini CLI](agents/Gemini-CLI/README.md) |
| CodeBuddy IDE | agents\CodeBuddy\setup.cmd | [CodeBuddy IDE](agents/CodeBuddy/README.md) |
| 泛微 Xiaoe.AI | agents\Xiaoe-AI\setup.cmd | [手动接入条件](agents/Xiaoe-AI/README.md) |

每个入口只处理所选客户端。根目录 install.cmd 提供等效的单选菜单，无需再跑一遍。客户端共用同一个本机 MCP、连接列表与权限。安装成功后完全退出客户端，重新打开并新建对话。

> 请用 dbeaver_bridge 实际查询 demo 中的 sales 表，按 region 汇总 amount，展示调用结果和 SQL。

预期为华东 170、华南 80。demo 只使用三行模拟数据。Skill 提供工具选择与结果核对指引，MCP 负责执行。可单独查看 [SKILL.md](skills/dbeaver-agent-bridge/SKILL.md)。

## 再接入真实数据库

1. 双击根目录 **configure.cmd**。要在编辑器中查看 SQL 时输入 dbeaver.exe 完整路径，只需直连可回车跳过。
2. 按下表选数据库，输入自定义别名，如 shop。填服务器、端口、库名、低权限账号和密码。密码只在本机输入，没有回显。只有在数据库已强制只读时才建议开启自动查询。默认关闭写入。
3. 看到连接成功后，回车结束添加。让智能体调用 connections，然后用 catalog 列出 shop 的表。原生模式按下节选择 7，使用 dbeaver_tools。
4. **check.cmd** 读取配置并通过 stdio 实测示例查询，不会替你登录客户端。**http.cmd** 仅供需要本机 HTTP 的客户端使用。

## 旧版路径错误

若出现 Actual environment location 或找不到指定路径，请重新下载新版并解压到新文件夹。新版将运行环境和配置放在 %USERPROFILE%\.dbeaver-agent-bridge 下，避开 Microsoft Store 对 LocalAppData 的重定向。无需手动删除旧环境。首次部署会尝试导入当前 Python 可见的旧版 profiles.json，并在更新匹配的旧注册时备份。若旧配置因商店隔离不可见，请重新添加连接。重复运行相同入口会复用环境及配置。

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

## 手动导入和排错

通用配置位于 %USERPROFILE%\.dbeaver-agent-bridge\mcp.json。合并已有客户端配置前会备份。文件含注释或同名自定义配置冲突时，保留原文件，手动复制通用配置中的 command 和 args。不要把 profiles.json 上传给客户端或发布到 GitHub。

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
