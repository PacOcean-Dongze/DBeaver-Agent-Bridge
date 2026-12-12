import getpass, json, os, shutil, sqlite3, sys, time, asyncio, secrets
from pathlib import Path
import tomlkit
import bridge as b

def save(path,text,backup=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name(path.name+"."+secrets.token_hex(5)+".tmp")
    temp.write_text(text,encoding="utf8")
    if backup and path.exists():
        shutil.copy2(path,path.with_name(path.name+"."+str(time.time_ns())+".bak"))
    os.replace(temp,path)

def dump(obj):
    return json.dumps(obj,indent=2,ensure_ascii=False)

def merge(path,entry):
    toml=path.suffix==".toml"
    text=path.read_text("utf-8-sig") if path.exists() else ("" if toml else "{}")
    obj=tomlkit.parse(text) if toml else json.loads(text)
    key="mcp_servers" if toml else "mcpServers"
    if key not in obj:
        obj[key]={}
    servers=obj[key]
    if "dbeaver_bridge" in servers:
        old=dict(servers["dbeaver_bridge"])
        if old==entry:
            return
        previous=Path(os.environ["LOCALAPPDATA"])/"DBeaverAgentBridge"
        legacy={"command":str(previous/"venv"/"Scripts"/"python.exe"),"args":["-X","utf8",str(previous/"bridge.py")]}
        if old!=legacy:
            raise ValueError("存在不同的同名配置，已跳过")
    if servers.get("dbeaver_bridge")!=entry:
        servers["dbeaver_bridge"]=entry
        save(path,tomlkit.dumps(obj) if toml else dump(obj),True)

def yes(msg):
    return input(msg+" [y/N] ").strip().lower()=="y"

CLIENTS={"workbuddy":(".workbuddy","mcp.json"),"gemini":(".gemini","settings.json"),
         "codex":(".codex","config.toml"),"codebuddy":(".codebuddy","mcp.json")}
SKILL="dbeaver-agent-bridge"

def client_path(target):
    folder,name=CLIENTS[target]
    root=Path.home()/folder
    if target=="codex":
        root=Path(os.getenv("CODEX_HOME",root))
    return root/name

def read_entry(path):
    text=path.read_text("utf-8-sig")
    if path.suffix==".toml":
        return tomlkit.parse(text).unwrap()["mcp_servers"]["dbeaver_bridge"]
    return json.loads(text)["mcpServers"]["dbeaver_bridge"]

async def verify(path):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    cfg=read_entry(path)
    if Path(cfg["command"])!=Path(sys.executable) or cfg["args"]!=["-X","utf8",str(b.ROOT/"bridge.py")]:
        raise ValueError("配置与本次安装路径不一致，停止测试")
    server=StdioServerParameters(command=sys.executable,args=cfg["args"])
    async with stdio_client(server) as streams,ClientSession(*streams) as client:
        await client.initialize()
        names=[tool.name for tool in (await client.list_tools()).tools]
        if "query" not in names:
            raise RuntimeError("未找到 query")
        result=await client.call_tool("query",{"name":"demo","sql":"SELECT region, SUM(amount) FROM sales GROUP BY region"})
        if result.isError:
            raise RuntimeError("示例查询失败")
        data=result.structuredContent or json.loads(result.content[0].text)
        if dict(data["rows"])!={"华东":170,"华南":80}:
            raise RuntimeError("示例数据不匹配，请检查 sample.sqlite3")
        print("通过",path,"|",len(names),"个 MCP 工具 | 华东 170，华南 80")

def register(target):
    dest=b.ROOT/"bridge.py"
    save(dest,Path(b.__file__).read_text("utf-8-sig"))
    entry={"command":sys.executable,"args":["-X","utf8",str(dest)]}
    export=b.ROOT/"mcp.json"
    save(export,dump({"mcpServers":{"dbeaver_bridge":entry}}))
    source=Path(__file__).parent/"skills"/SKILL/"SKILL.md"
    path=export
    if target in CLIENTS:
        path=client_path(target)
        print("仅配置",target,path)
        try:
            merge(path,entry)
        except Exception:
            print("无法合并，保留原文件。请核对同名条目或 JSON 格式。通用配置",export)
            raise
        if target in ("workbuddy","codex","gemini"):
            skill=path.parent/"skills"/SKILL/"SKILL.md"
            body=source.read_text("utf-8-sig")
            if not skill.exists() or skill.read_text("utf-8-sig")!=body:
                save(skill,body,True)
            print("Skill",skill)
    else:
        print("请在支持本机 stdio 的客户端手动导入",export)
        print("支持本机 HTTP 时可运行 http.cmd。仅云端的客户端不能访问此本机地址。")
    asyncio.run(verify(path))
    print("已完成。完全退出并重新打开客户端，新建对话。")
    print("试试：用 dbeaver_bridge 查询 demo 的 sales 表，按 region 汇总 amount。")
    print("添加自己的数据库请双击根目录 configure.cmd。无需启动 http.cmd。")

def demo():
    path=b.ROOT/"sample.sqlite3"
    if not path.exists():
        with sqlite3.connect(path) as c:
            c.execute("create table sales(id integer primary key, region text, amount integer)")
            c.executemany("insert into sales values(?,?,?)",[(1,"华东",120),(2,"华南",80),(3,"华东",50)])
    return dict(kind="sqlite",database=str(path),write=False,confirm_read=False)

def new_profile(kind):
    if kind=="native":
        p=dict(kind=kind,url=input("粘贴 DBeaver 本机 MCP Endpoint：").strip())
        tools=asyncio.run(b.native(p))
        if not tools:
            raise ValueError("未检测到兼容的 DBeaver 只读工具")
        print("可用工具",list(tools))
        return p
    if kind=="sqlite":
        p=dict(kind=kind,database=str(Path(input("已有 SQLite 文件：").strip().strip('"')).resolve(strict=True)))
    else:
        port=b.DRIVERS[kind][1]
        p=dict(kind=kind,host=input("服务器 [127.0.0.1]：").strip() or "127.0.0.1",
               port=int(input("端口 ["+str(port)+"]：") or port),
               database=input("Oracle Service Name：" if kind=="oracle" else "数据库名：").strip(),
               user=input("专用低权限用户名：").strip(),secret=b.protect(getpass.getpass("密码（不回显）：")))
    with b.engine(p).connect() as c:
        c.exec_driver_sql("SELECT 1 FROM DUAL" if kind=="oracle" else "SELECT 1").first()
    print("连接成功。请使用数据库端已限制权限的账号。")
    p["write"]=yes("这是专用实验库，启用逐次弹窗确认的写入？")
    p["confirm_read"]=p["write"] or not yes("已使用只读账号，允许自动执行 SELECT？")
    return p

def main(target):
    if target=="menu":
        print("1 WorkBuddy   2 Gemini CLI   3 Codex   4 CodeBuddy   5 Xiaoe.AI   6 仅导出")
        target={"1":"workbuddy","2":"gemini","3":"codex","4":"codebuddy","5":"xiaoe","6":"export"}.get(input("只选一个编号：").strip())
    if target not in (*CLIENTS,"xiaoe","export","configure"):
        raise SystemExit("请从 agents 目录选择对应客户端的 setup.cmd。")
    b.ROOT.mkdir(parents=True,exist_ok=True)
    legacy=Path(os.environ["LOCALAPPDATA"])/"DBeaverAgentBridge"/"profiles.json"
    if not b.CONFIG.exists() and legacy.is_file():
        config=json.loads(legacy.read_text("utf-8-sig"))
        config["profiles"].pop("demo",None)
        print("保留旧目录并导入已有连接。")
    else:
        config=b.load()
    profiles=config["profiles"]
    if "demo" not in profiles:
        profiles["demo"]=demo()
    if "http_token" not in config:
        config["http_token"]=b.protect(secrets.token_urlsafe(32))
    print("DBeaver Agent Bridge | Windows x64 | 连接信息仅保存到本机")
    guess=config.get("dbeaver") or shutil.which("dbeaver.exe") or next((str(x) for x in
        [Path(os.environ["ProgramFiles"])/"DBeaver/dbeaver.exe",Path(os.environ["LOCALAPPDATA"])/"DBeaver/dbeaver.exe"] if x.is_file()),"")
    if target!="configure":
        if guess and Path(guess).is_file():
            config["dbeaver"]=guess
        save(b.CONFIG,dump(config))
        register(target)
        return
    print("连接会对本机所有已接入此 MCP 的客户端可见。")
    exe=input("dbeaver.exe 路径，回车保留或跳过 ["+guess+"]：").strip().strip('"') or guess
    if exe:
        if Path(exe).name.lower()!="dbeaver.exe" or not Path(exe).is_file():
            print("未找到 dbeaver.exe，保留原设置。仍可配置数据库直连。")
        else:
            config["dbeaver"]=str(Path(exe).resolve())
    save(b.CONFIG,dump(config))
    while True:
        print("当前连接",", ".join(profiles))
        kinds=["mysql","mariadb","postgres","mssql","oracle","sqlite","native"]
        print("1 MySQL  2 MariaDB  3 PostgreSQL  4 SQL Server  5 Oracle  6 SQLite  7 DBeaver 原生 MCP")
        sel=input("加连接请输入编号，回车保存退出：").strip()
        if not sel:
            break
        if sel not in list("1234567"):
            continue
        name=input("连接别名（英文数字下划线）：").strip()
        if not b.re.fullmatch("[a-zA-Z0-9_]{1,40}",name) or name=="demo":
            continue
        if name in profiles and not yes("替换已有连接 "+name+"？"):
            continue
        try:
            p=new_profile(kinds[int(sel)-1])
        except Exception as e:
            print("连接失败，未保存。请检查网络、账号、端口及数据库名。",type(e).__name__,getattr(e,"code",""))
            continue
        profiles[name]=p
        save(b.CONFIG,dump(config))
    print("已保存。下次调用 connections 即可查看。")

if __name__=="__main__":
    action=sys.argv[1] if len(sys.argv)>1 else "menu"
    if action=="http":
        print("仅限本机 http://127.0.0.1:18761/mcp  请勿分享或截图以下令牌")
        print("Authorization: Bearer "+b.reveal(b.load()["http_token"]),flush=True)
        asyncio.run(b.cli())
    elif action=="check":
        asyncio.run(verify(b.ROOT/"mcp.json"))
        for target in CLIENTS:
            path=client_path(target)
            if path.is_file() and "dbeaver_bridge" in path.read_text("utf-8-sig"):
                asyncio.run(verify(path))
    else:
        main(action)
