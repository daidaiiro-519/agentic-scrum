"""Separate chat processes, one temporary Jamlow database. No user data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import Popen, PIPE, run
import json
import itertools
import sys
import os
import sqlite3
from playwright.sync_api import sync_playwright

exe = str(Path(sys.argv[1]).resolve())
note = dict(item="T-10", title="再開テスト", decision="採用せず保留", next="どの案を試す？", harness="前提を確認する")
save = dict(expected=0, confirm=True, includeHarness=True, note=note)
ids = itertools.count(1)

def cli(mode, data=None):
    return run([*cmd, mode], input=json.dumps(data) if data else None, encoding="utf-8", capture_output=True)

def resume():
    return json.loads(cli("resume").stdout)

def rpc(method, params):
    i = next(ids)
    server.stdin.write(json.dumps(dict(jsonrpc="2.0", id=i, method=method, params=params))+"\n")
    server.stdin.flush()
    while True:
        msg = json.loads(server.stdout.readline())
        if msg.get("id") == i:
            assert "error" not in msg, msg
            return msg["result"]

def call(name, args):
    return rpc("tools/call", dict(name=name, arguments=args))

host = """<iframe sandbox="allow-scripts"></iframe>
<script>
const frame = document.querySelector("iframe");
window.onmessage=async ({source,data:m})=>{
 if(source!==frame.contentWindow) return
 const post=fields=>source.postMessage({jsonrpc:"2.0",...fields},"*")
 if(m.method==="ui/initialize"){
   post({id:m.id,result:{protocolVersion:m.params.protocolVersion,hostInfo:{name:"test",version:"1"},hostCapabilities:{serverTools:{},updateModelContext:{structuredContent:{}}},hostContext:{}}})
 }else if(m.method==="ui/notifications/initialized"){
   post({method:"ui/notifications/tool-result",params:await tool("jamlow_resume",{})})
 }else if(m.method==="tools/call"){
   post({id:m.id,result:await tool(m.params.name,m.params.arguments)})
 }else if(m.method==="ui/update-model-context"){
   window.last=m.params.structuredContent
   post({id:m.id,result:{}})
 }
}
</script>"""

with TemporaryDirectory() as tmp:
    db = str(Path(tmp)/"chat.db")
    cmd = [exe, "-db", db]
    assert resume()["revision"] == 0
    for bad in [dict(save,confirm=False),dict(save,includeHarness=False),dict(save,raw="full text")]:
        assert cli("save",bad).returncode != 0
    assert resume()["revision"] == 0
    assert cli("save",save).returncode == 0
    assert resume()["note"] == note
    assert cli("save",save).returncode != 0
    with Popen([*cmd,"mcp"], stdin=PIPE, stdout=PIPE, encoding="utf-8") as server, Popen([*cmd,"view"],stdout=PIPE,encoding="utf-8") as view:
        try:
            url=view.stdout.readline().strip()
            rpc("initialize",dict(protocolVersion="2025-11-25",capabilities={},clientInfo=dict(name="test",version="1")))
            server.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
            tools={t["name"]:t for t in rpc("tools/list",{})["tools"]}
            uri=tools["jamlow_resume"]["_meta"]["ui"]["resourceUri"]
            html=rpc("resources/read",dict(uri=uri))["contents"][0]["text"]
            assert call("jamlow_resume",{})["structuredContent"] == resume()
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.getenv("CHROME"))
                page=browser.new_page(viewport={"width":390,"height":780})
                page.set_default_timeout(5000)
                page.on("pageerror",lambda e:print(str(e)[:150]))
                page.goto(url)
                page.get_by_text(note["title"]).wait_for()
                page.get_by_role("button",name="ハーネス").click()
                page.get_by_text("選択を保存しました。").wait_for()
                assert resume()["focus"]=="harness"
                assert call("jamlow_focus",dict(expected=1,item="T-10",focus="product"))["isError"]
                assert call("jamlow_focus",dict(expected=2,item="T-11",focus="none"))["isError"]
                proposals=json.loads((Path(__file__).resolve().parents[1]/"07-Local/product.json").read_text(encoding="utf-8"))
                for proposal in proposals + proposals[:1]:
                    assert cli("propose",proposal).returncode==0
                assert cli("propose",dict(proposals[0],title="conflict")).returncode!=0
                def board():
                    return json.loads(cli("backlog").stdout)
                assert len(board()["items"])==len(proposals)
                page.get_by_text("バックログ",exact=True).click()
                page.get_by_text("JP-02",exact=False).first.click()
                page.get_by_text("次の相談で参照できます。").wait_for()
                assert board()["selected"]=="JP-02"
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                page.set_viewport_size({"width":1070,"height":780})
                page.get_by_text("完成イメージ",exact=True).click()
                page.get_by_text("前回は、自由入力",exact=False).wait_for()
                page.get_by_text("受け入れ条件",exact=True).click()
                page.get_by_text("保留する",exact=True).click()
                page.get_by_text("保留しました。").wait_for()
                assert board()["items"][1]["status"]=="deferred"
                page.get_by_text("採用する",exact=True).click()
                page.get_by_text("採用しました。開発は未着手です。").wait_for()
                assert board()["items"][1]["status"]=="pbi"
                assert resume()["revision"]==2
                page.close()
                page=browser.new_page()
                page.set_default_timeout(5000)
                page.expose_function("tool",call)
                page.route("http://localhost/host", lambda route: route.fulfill(content_type="text/html",body=host))
                page.goto("http://localhost/host")
                page.locator("iframe").evaluate("(el,html)=>el.srcdoc=html",html)
                frame=page.frame_locator("iframe")
                frame.get_by_text(note["title"]).wait_for()
                frame.get_by_role("button",name="指定なし").click()
                page.wait_for_function("window.last?.focus==='none'")
                assert page.evaluate("window.last")==dict(revision=3,item="T-10",focus="none")
                assert resume()["focus"]=="none"
                browser.close()
            new=dict(item="T-11",title="別の項目",decision="未定",next="何を試す？")
            assert call("jamlow_save",dict(expected=3,confirm=True,includeHarness=False,note=new))["structuredContent"]["note"]==new
            assert resume()==dict(revision=4,focus="product",note=new)
        finally:
            server.stdin.close()
            view.terminate()
    with sqlite3.connect(db) as conn:
        assert conn.execute("select kind from jamlow_journal order by revision").fetchall()==[("record",),("focus",),("focus",),("record",)]
    conn.close()
    print("PASS CLI, consent, revision, live UI, MCP iframe context, clear, new chat")
