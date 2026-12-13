import asyncio, tempfile, sys, os, json
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import bridge as b
import setup_bridge as setup

async def check(tmp):
    b.ROOT=tmp/".dbeaver-agent-bridge"
    b.ROOT.mkdir()
    b.CONFIG=b.ROOT/"profiles.json"
    demo=setup.demo()
    config={"profiles":{"demo":demo,"lab":dict(demo,write=True)}}
    setup.save(b.CONFIG,json.dumps(config))
    assert b.reveal(b.protect("test"))=="test"
    for suffix in ["json","toml"]:
        path=tmp/("test."+suffix)
        path.write_text('{"keep":true}' if suffix=="json" else "keep = true\n",encoding="utf8")
        for _ in range(2):
            setup.merge(path,dict(command=sys.executable,args=["-X","utf8","bridge.py"]))
        assert "keep" in path.read_text("utf8")
    for kind in b.DRIVERS:
        if kind!="sqlite":
            db=b.engine(dict(kind=kind,user="test",secret=b.protect("test"),database="test",host="localhost",port=b.DRIVERS[kind][1]))
            assert db.dialect
        b.validate("SELECT 1 FROM DUAL" if kind=="oracle" else "SELECT 1",kind)
    for sql in ["DROP TABLE t","UPDATE t SET x=2","DELETE FROM t","SELECT 1; SELECT 2","WITH d AS (DELETE FROM t RETURNING *) SELECT * FROM d"]:
        try:
            b.validate(sql,"postgres",not sql.startswith(("SELECT","WITH")))
        except ValueError:
            continue
        raise AssertionError(sql)
    server=StdioServerParameters(command=sys.executable,args=["-X","utf8",b.__file__],env={"USERPROFILE":str(tmp)})
    async with stdio_client(server) as streams, ClientSession(*streams) as client:
        await client.initialize()
        assert len((await client.list_tools()).tools)==14
        for tool,args,expect in [("connections",{},"demo"),
            ("current_database",{},"hint"),
            ("list_databases",{"name":"demo"},"main"),
            ("test_connection",{"name":"demo"},"connected"),
            ("switch_database",{"name":"demo"},"stdio"),
            ("switch_database",{"name":"demo","database":"other"},None),
            ("current_database",{},"demo"),
            ("sync_connections",{"name":"demo"},"schemas"),
            ("add_connection",{"name":"demo","database":"other","alias":"demo"},None),
            ("query",{"name":"@current","sql":"SELECT SUM(amount) FROM sales"},"250"),("catalog",{"name":"demo"},"sales"),
            ("describe",{"name":"demo","table":"sales"},"amount"),
            ("query",{"name":"demo","sql":"SELECT SUM(amount) AS total FROM sales"},"250"),
            ("write_sql",{"name":"demo","sql":"INSERT INTO sales VALUES (4,'test',1)"},None),
            ("query",{"name":"demo","sql":"DELETE FROM sales"},None)]:
            r=await client.call_tool(tool,args)
            assert r.isError==(expect is None) and (not expect or expect in str(r.content)),str(r.content)[:300]
    print("OK | MCP stdio, SQLite, drivers, configuration and SQL policy")

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        asyncio.run(check(Path(tmp)))
