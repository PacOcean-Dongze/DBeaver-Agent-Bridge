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
    if "dbeaver_bridge" in servers and dict(servers["dbeaver_bridge"])!=entry:
        raise ValueError("存在不同的同名配置，已跳过")
    if "dbeaver_bridge" not in servers:
        servers["dbeaver_bridge"]=entry
        save(path,tomlkit.dumps(obj) if toml else dump(obj),True)

def yes(msg):
    return input(msg+" [y/N] ").strip().lower()=="y"

def register():
    dest=b.ROOT/"bridge.py"
    save(dest,Path(b.__file__).read_text("utf-8-sig"))
    entry={"command":sys.executable,"args":["-X","utf8",str(dest)]}
    export=b.ROOT/"mcp.json"
    save(export,dump({"mcpServers":{"dbeaver_bridge":entry}}))
    print("通用 MCP 配置文件",export)
    home=Path.home()
    clients={"1":home/".workbuddy/mcp.json","2":home/".gemini/settings.json",
             "3":Path(os.getenv("CODEX_HOME",home/".codex"))/"config.toml",
             "4":home/".codebuddy/mcp.json"}
    default="".join(k for k,v in clients.items() if v.parent.exists()) or "0"
    print("1 WorkBuddy  2 Gemini CLI  3 Codex  4 CodeBuddy IDE  0 仅导出")
    choices=input("要注册的客户端编号可连写，回车默认 "+default+"：").strip() or default
    for k,path in clients.items():
        if k in choices:
            try:
                merge(path,entry)
                print("已注册",path)
            except Exception as e:
                print("未修改",path,type(e).__name__,"请手动合并通用配置")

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

def main():
    b.ROOT.mkdir(parents=True,exist_ok=True)
    config=b.load()
    profiles=config["profiles"]
    if "demo" not in profiles:
        profiles["demo"]=demo()
    if "http_token" not in config:
        config["http_token"]=b.protect(secrets.token_urlsafe(32))
    print("DBeaver Agent Bridge | Windows x64 | 连接信息仅保存到本机")
    guess=config.get("dbeaver") or shutil.which("dbeaver.exe") or next((str(x) for x in
        [Path(os.environ["ProgramFiles"])/"DBeaver/dbeaver.exe",Path(os.environ["LOCALAPPDATA"])/"DBeaver/dbeaver.exe"] if x.is_file()),"")
    exe=input("dbeaver.exe 路径，回车保留或跳过 ["+guess+"]：").strip().strip('"') or guess
    if exe and Path(exe).name.lower()=="dbeaver.exe" and Path(exe).is_file():
        config["dbeaver"]=str(Path(exe).resolve())
    save(b.CONFIG,dump(config))
    while True:
        print("当前连接",", ".join(profiles))
        kinds=["mysql","mariadb","postgres","mssql","oracle","sqlite","native"]
        print("1 MySQL  2 MariaDB  3 PostgreSQL  4 SQL Server  5 Oracle  6 SQLite  7 DBeaver 原生 MCP")
        sel=input("加连接请输入编号，回车进入客户端配置：").strip()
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
    register()
    print("在客户端试试：用 dbeaver_bridge 查询 demo 的 sales 表，按 region 汇总 amount。")

if __name__=="__main__":
    if "--http" in sys.argv:
        print("仅限本机 http://127.0.0.1:18761/mcp  请勿分享或截图以下令牌")
        print("Authorization: Bearer "+b.reveal(b.load()["http_token"]),flush=True)
        sys.argv[1:]=["http"]
        asyncio.run(b.cli())
    else:
        main()
