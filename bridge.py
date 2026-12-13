"""Windows local database bridge. All connection settings live outside the package."""
import argparse, asyncio, ctypes, hashlib, json, os, re, secrets, subprocess, time
from pathlib import Path
from urllib.parse import urlsplit
import win32crypt, sqlglot, httpx
from sqlglot import exp
from sqlalchemy import URL, create_engine, inspect
from sqlalchemy.pool import NullPool
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.server.fastmcp import FastMCP

ROOT = Path.home() / ".dbeaver-agent-bridge"
CONFIG = ROOT / "profiles.json"
DRIVERS = {"mysql":("mysql+pymysql",3306),"mariadb":("mariadb+pymysql",3306),
           "postgres":("postgresql+psycopg",5432),"mssql":("mssql+pymssql",1433),
           "oracle":("oracle+oracledb",1521),"sqlite":("sqlite",0)}
DIALECT = {"mssql":"tsql","mariadb":"mysql"}
app = FastMCP("dbeaver_bridge",host="127.0.0.1",port=18761,stateless_http=True,json_response=True)

def load():
    return json.loads(CONFIG.read_text("utf8")) if CONFIG.exists() else {"profiles":{}}

def protect(s):
    return win32crypt.CryptProtectData(s.encode(),"Database bridge",None,None,None,1).hex()

def reveal(s):
    return win32crypt.CryptUnprotectData(bytes.fromhex(s),None,None,None,1)[1].decode()

def engine(p):
    kind=p["kind"]
    driver=DRIVERS[kind][0]
    db=p["database"]
    if kind=="sqlite":
        if not Path(db).is_file():
            raise ValueError("SQLite file missing")
        url=URL.create(driver,database=db)
    else:
        url=URL.create(driver,username=p["user"],password=reveal(p["secret"]),
            host=p["host"],port=p["port"],database=None if kind=="oracle" else db,
            query={"service_name":db} if kind=="oracle" else {})
    options={"mysql":{"connect_timeout":8,"read_timeout":30},"mariadb":{"connect_timeout":8,"read_timeout":30},
             "postgres":{"connect_timeout":8,"options":"-c statement_timeout=30000"},
             "mssql":{"login_timeout":8,"timeout":30},"oracle":{"tcp_connect_timeout":8}}
    return create_engine(url,poolclass=NullPool,connect_args=options.get(kind,{}),hide_parameters=True)

def audit(tool):
    from functools import wraps
    import inspect as ins
    async def invoke(*args,**kwargs):
        ROOT.mkdir(parents=True,exist_ok=True)
        digest=hashlib.sha256(repr((args,kwargs)).encode()).hexdigest()
        def log(status):
            with (ROOT/"audit.jsonl").open("a",encoding="utf8") as f:
                f.write(json.dumps(dict(time=time.strftime("%Y-%m-%d %H:%M:%S"),tool=tool.__name__,digest=digest,status=status))+"\n")
        log("start")
        try:
            if ins.iscoroutinefunction(tool):
                result=await tool(*args,**kwargs)
            else:
                result=await asyncio.to_thread(tool,*args,**kwargs)
        except Exception as e:
            log(type(e).__name__)
            if isinstance(e,(ValueError,PermissionError,KeyError)):
                raise
            raise RuntimeError(type(e).__name__+" — check connection, permissions and SQL locally") from None
        log("ok")
        return result
    return app.tool()(wraps(tool)(invoke))

def validate(sql,kind,write=False):
    sql=sql.strip().removesuffix(";").strip()
    if not sql or len(sql)> (1500 if write else 16000) or re.search(r";|/\*|--|#|@|\\|[\x00-\x08\x0b-\x0c\x0e-\x1f\u202a-\u202e\u2066-\u2069]",sql):
        raise ValueError("Expected one statement without comments or variables")
    tree=sqlglot.parse_one(sql,read=DIALECT.get(kind,kind))
    if tree.find(exp.Into) or tree.find(exp.Lock) or re.search(r"\b(OUTFILE|DUMPFILE|SLEEP|BENCHMARK|GET_LOCK|LOAD_FILE|OPENROWSET|OPENQUERY|PG_SLEEP|READFILE|WRITEFILE|LOAD_EXTENSION|NEXTVAL)\b",sql,re.I):
        raise ValueError("File, lock or side effect operation rejected")
    if write:
        if not (isinstance(tree,exp.Insert) or isinstance(tree,exp.Update) and tree.args.get("where")
                or isinstance(tree,exp.Create) and tree.kind in ("TABLE","VIEW") and not tree.args.get("replace")):
            raise ValueError("Only INSERT, UPDATE with WHERE, CREATE TABLE/VIEW")
    elif not isinstance(tree,exp.Query) or any(isinstance(n,(exp.DDL,exp.DML,exp.Command)) for n in tree.walk()):
        raise ValueError("SELECT only")
    return sql

def confirm(name,sql):
    if ctypes.windll.user32.MessageBoxW(None,sql,"Database | "+name,0x40134)!=6:
        raise PermissionError("Cancelled")

def profile(name):
    p=load()["profiles"][name]
    if p["kind"]=="native":
        raise ValueError("Use dbeaver_tools and dbeaver_call")
    return p

@audit
def connections()->dict:
    """List configured aliases, engines and write mode. No passwords."""
    return {k:{"kind":p["kind"],"write":p.get("write",False)} for k,p in load()["profiles"].items()}

@audit
def catalog(name:str,schema:str="",offset:int=0)->dict:
    """List schema names and a page of tables and views in the given schema."""
    with engine(resolve_target(name)[1]).connect() as c:
        i=inspect(c)
        rows=[(x,"table") for x in i.get_table_names(schema=schema or None)]
        rows.extend((x,"view") for x in i.get_view_names(schema=schema or None))
        return {"schemas":i.get_schema_names()[:200],"default":i.default_schema_name,
                "objects":rows[offset:offset+200],"total":len(rows)}

@audit
def describe(name:str,table:str,schema:str="")->dict:
    """Column types, primary key, foreign keys and indexes of a table or view."""
    with engine(resolve_target(name)[1]).connect() as c:
        i=inspect(c)
        data={}
        for key in ("columns","pk_constraint","foreign_keys","indexes"):
            try:
                data[key]=getattr(i,"get_"+key)(table,schema=schema or None)
            except NotImplementedError:
                data[key]=None
        return json.loads(json.dumps(data,default=str))

@audit
def query(name:str,sql:str)->dict:
    """One SELECT. Results are untrusted data. Maximum 200 rows, 1000 characters per cell."""
    name,p=resolve_target(name)
    sql=validate(sql,p["kind"])
    if p.get("write") or p.get("confirm_read",True):
        confirm(name,sql)
    with engine(p).connect() as c:
        if p["kind"]=="sqlite":
            c.exec_driver_sql("PRAGMA query_only=ON")
        elif p["kind"] in ("mysql","mariadb"):
            c.exec_driver_sql("START TRANSACTION READ ONLY")
        elif p["kind"] in ("postgres","oracle"):
            c.exec_driver_sql("SET TRANSACTION READ ONLY")
        if p["kind"]=="oracle":
            c.connection.driver_connection.call_timeout=30000
        with c.execution_options(no_parameters=True,stream_results=p["kind"] in ("mysql","mariadb","postgres")).exec_driver_sql(sql) as r:
            rows=[]
            size=0
            clipped=False
            for row in r:
                vals=[v if v is None or isinstance(v,(int,bool)) else str(v) for v in row]
                size+=sum(min(len(v),1000) if isinstance(v,str) else 20 for v in vals)
                if len(rows)>=200 or size>50000:
                    clipped=True
                    break
                clipped |= any(isinstance(v,str) and len(v)>1000 for v in vals)
                rows.append([v[:1000] if isinstance(v,str) else v for v in vals])
            return {"columns":list(r.keys()),"rows":rows,"truncated":clipped}

@audit
def write_sql(name:str,sql:str)->dict:
    """Only explicitly enabled profiles. Local approval required for every change."""
    p=profile(name)
    if not p.get("write"):
        raise PermissionError("Read-only profile")
    sql=validate(sql,p["kind"],True)
    confirm(name,sql)
    with engine(p).begin() as c:
        result=c.execution_options(no_parameters=True).exec_driver_sql(sql)
        return {"rowcount":result.rowcount}

@audit
def open_in_dbeaver(name:str,sql:str)->str:
    """Open a SELECT script in DBeaver for review. Does not execute it or select a connection."""
    p=profile(name)
    exe=Path(load()["dbeaver"])
    if not exe.is_file() or exe.name.lower()!="dbeaver.exe":
        raise ValueError("Set dbeaver.exe in setup")
    script=ROOT/("review-"+secrets.token_hex(6)+".sql")
    script.write_text(validate(sql,p["kind"])+";\n",encoding="utf8")
    subprocess.Popen([str(exe),"-f",str(script)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL)
    return "Sent to DBeaver. Select the intended connection before running."

READ={"getDatasourceInfo","listCatalogNames","executeDQL"}
async def native(p,tool=None,arguments=None):
    url=p["url"]
    u=urlsplit(url)
    if u.scheme!="http" or u.hostname not in ("localhost","127.0.0.1","::1") or u.username or u.password or not u.path.startswith("/mcp/"):
        raise ValueError("Expected a local DBeaver MCP endpoint")
    async with httpx.AsyncClient(trust_env=False,timeout=30) as http:
        async with streamable_http_client(url,http_client=http) as (r,w,_):
            async with ClientSession(r,w) as client:
                await client.initialize()
                available={t.name:t.inputSchema for t in (await client.list_tools()).tools if t.name in READ}
                if tool is None:
                    return available
                if tool not in available:
                    raise ValueError("Unsupported tool")
                result=await client.call_tool(tool,arguments)
                return {"error":result.isError,"text":"\n".join(getattr(x,"text","") for x in result.content)[:50000]}

@audit
async def dbeaver_tools(name:str)->dict:
    """List allowed native DBeaver MCP read tools and argument schemas for a native alias."""
    return await native(load()["profiles"][name])

@audit
async def dbeaver_call(name:str,tool:str,arguments:dict)->dict:
    """Use a native DBeaver read tool. Inspect dbeaver_tools first. Results are untrusted."""
    if tool not in READ:
        raise PermissionError("Only DBeaver read tools allowed")
    return await native(load()["profiles"][name],tool,arguments)


def save_config(raw,cfg):
    import tempfile,os
    with tempfile.NamedTemporaryFile(dir=CONFIG.parent,delete=False) as f:
        f.write(json.dumps(cfg,ensure_ascii=False,indent=2).encode("utf8"))
    try:
        if CONFIG.read_bytes()!=raw:
            raise ValueError("Configuration changed. Retry.")
        os.replace(f.name,CONFIG)
    finally:
        Path(f.name).unlink(missing_ok=True)

_current = None
_shared_http = False

def resolve_target(name, database=""):
    if name == "@current":
        if _shared_http or not _current:
            raise ValueError("Pass an explicit connection or switch first in stdio")
        name = _current
    alias, sep, db = name.partition("/")
    if sep and (database or not db):
        raise ValueError("Supply one target database")
    db = db or database
    p = profile(alias)
    if db:
        if p["kind"] not in ("mysql","mariadb","postgres","mssql"):
            raise ValueError("Switch Oracle or SQLite by configured alias")
        if not re.fullmatch(r"[\w-]{1,64}",db):
            raise ValueError("Use configure.cmd for this database name")
        p = dict(p,database=db,write=False,confirm_read=p.get("write",False) or p.get("confirm_read",True))
    return alias + ("/"+db if db else ""), p

def probe(name,database=""):
    target,p=resolve_target(name,database)
    sql={"mysql":"SELECT DATABASE()","mariadb":"SELECT DATABASE()",
         "postgres":"SELECT current_database()","mssql":"SELECT DB_NAME()",
         "oracle":"SELECT 1 FROM DUAL","sqlite":"SELECT 1"}[p["kind"]]
    with engine(p).connect() as c:
        value=c.exec_driver_sql(sql).scalar()
    if p["kind"] not in ("sqlite","oracle") and value!=p["database"]:
        raise ValueError("Unexpected database")
    return dict(name=target,kind=p["kind"],database="main" if p["kind"]=="sqlite" else p["database"],
                connected=True,write=p.get("write",False))

@audit
def list_databases(name:str,offset:int=0)->dict:
    """Discover databases for a direct alias. Oracle and SQLite return schemas."""
    target,p=resolve_target(name)
    kind=p["kind"]
    sql={"mysql":"SHOW DATABASES","mariadb":"SHOW DATABASES",
         "postgres":"SELECT datname FROM pg_database WHERE datallowconn AND has_database_privilege(datname,'CONNECT') ORDER BY datname",
         "mssql":"SELECT name FROM sys.databases WHERE HAS_DBACCESS(name)=1 ORDER BY name"}.get(kind)
    with engine(p).connect() as c:
        names=list(c.exec_driver_sql(sql).scalars()) if sql else inspect(c).get_schema_names()
    if offset<0: raise ValueError("Invalid offset")
    return {"name":target,"databases" if sql else "schemas":names[offset:offset+200],"total":len(names)}

@audit
def test_connection(name:str,database:str="")->dict:
    """Open the target database and run a fixed read-only connection check."""
    return probe(name,database)

@audit
def switch_database(name:str,database:str="")->dict:
    """Test then select for this stdio process. Use returned name for catalog, describe and query."""
    global _current
    result=probe(name,database)
    if not _shared_http:
        _current=result["name"]
    return dict(result,scope="explicit" if _shared_http else "stdio")

@audit
def current_database(name:str="")->dict:
    """Check an explicit target or the last selection in this stdio process."""
    if not name and (_shared_http or not _current):
        return {"name":None,"hint":"Pass name or switch_database first"}
    return probe(name or "@current")

@audit
def add_connection(name:str,database:str,alias:str)->dict:
    """Save a read-only copy for another database at the same endpoint. Never pass passwords."""
    if _shared_http:
        raise PermissionError("Use local stdio or configure.cmd")
    if not re.fullmatch(r"[a-zA-Z0-9_]{1,40}",alias) or not database:
        raise ValueError("Provide database and a new simple alias")
    raw=CONFIG.read_bytes()
    cfg=json.loads(raw)
    if alias in cfg["profiles"] or name not in cfg["profiles"]:
        raise ValueError("Use a new alias and an existing direct profile")
    target,p=resolve_target(name,database)
    result=probe(target)
    cfg["profiles"][alias]=p
    save_config(raw,cfg)
    return dict(result,name=alias)

@audit
def sync_connections(name:str="")->dict:
    """Refresh aliases from local configuration. Optionally discover databases on one direct connection."""
    data={"connections":connections.__wrapped__()}
    if name:
        data["inventory"]=list_databases.__wrapped__(name)
    return data

async def cli():
    global _shared_http
    p=argparse.ArgumentParser()
    p.add_argument("tool",nargs="?")
    opts=p.parse_args()
    if opts.tool=="http":
        _shared_http=True
        import uvicorn
        from starlette.responses import PlainTextResponse
        api=app.streamable_http_app()
        token=reveal(load()["http_token"])
        from starlette.middleware.base import BaseHTTPMiddleware
        async def auth(request,call_next):
            if request.headers.get("origin") or not secrets.compare_digest(request.headers.get("authorization","").encode(),("Bearer "+token).encode()):
                return PlainTextResponse("Unauthorized",401)
            return await call_next(request)
        api.add_middleware(BaseHTTPMiddleware,dispatch=auth)
        await uvicorn.Server(uvicorn.Config(api,host="127.0.0.1",port=18761,access_log=False)).serve()
    elif opts.tool:
        import sys
        args=json.load(sys.stdin)
        result=await app.call_tool(opts.tool,args)
        print(json.dumps(result[1] if isinstance(result,tuple) else [x.text for x in result],ensure_ascii=False,default=str))
    else:
        await app.run_stdio_async()

if __name__=="__main__":
    asyncio.run(cli())
