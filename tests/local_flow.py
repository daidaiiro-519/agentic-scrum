"""Drive the embedded app via an iframe host stub and the actual stdio executable."""
import itertools
import os
from contextlib import closing
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

EXE = Path(sys.argv[1] if len(sys.argv) > 1 else "bin/relay").resolve()
ids = itertools.count(1)
sample = dict(id="R-01", title="再注文で前回との価格差を見せる",
              outcome="前回より高いとき、買い物かごに入れる前に気づける。",
              criterion="前回1,100円、今回1,200円なら「＋100円」と表示する。")


def rpc(method, params):
    seq = next(ids)
    proc.stdin.write(json.dumps(dict(jsonrpc="2.0", id=seq, method=method, params=params)) + "\n")
    proc.stdin.flush()
    while True:
        response = json.loads(proc.stdout.readline())
        if response.get("id") == seq:
            assert "error" not in response, response.get("error")
            return response["result"]


def call(name, args):
    return rpc("tools/call", dict(name=name, arguments=args))


def start():
    global proc
    proc = subprocess.Popen([EXE, "-db", db], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    rpc("initialize", dict(protocolVersion="2025-11-25", capabilities={},
                           clientInfo=dict(name="test", version="1")))
    proc.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
    proc.stdin.flush()


def stop():
    proc.stdin.close()
    assert proc.wait(timeout=6) == 0


HOST = """<iframe title="Relay" sandbox="allow-scripts"></iframe>
<script>
const frame = document.querySelector('iframe')
window.onmessage=async ({source,data:m})=>{
 if(source!==frame.contentWindow) return
 const post=fields=>source.postMessage({jsonrpc:'2.0',...fields},'*')
 if(m.method==='ui/initialize'){
  post({id:m.id,result:{protocolVersion:m.params.protocolVersion,
    hostInfo:{name:'test',version:'1'},hostCapabilities:{serverTools:{}},hostContext:{}}})
 }else if(m.method==='ui/notifications/initialized'){
  post({method:'ui/notifications/tool-result',params:await tool('relay_inbox',{})})
 }else if(m.method==='tools/call'){
  post({id:m.id,result:await tool(m.params.name,m.params.arguments)})
 }
}
</script>"""

with tempfile.TemporaryDirectory() as work:
    db = Path(work) / "test.db"
    start()
    try:
        tools = {t["name"]: t for t in rpc("tools/list", {})["tools"]}
        assert tools["relay_decide"]["_meta"]["ui"]["visibility"] == ["app"]
        uri = tools["relay_inbox"]["_meta"]["ui"]["resourceUri"]
        resource = rpc("resources/read", {"uri": uri})["contents"][0]
        assert resource["mimeType"] == "text/html;profile=mcp-app"
        assert call("relay_inbox", {})["structuredContent"]["items"] == []
        assert call("relay_propose", sample)["structuredContent"]["items"][0]["version"] == 1
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=os.getenv("CHROME") or shutil.which("chromium"))
            page = b.new_page()
            page.set_default_timeout(6000)
            page.on("pageerror", lambda e: print(str(e)[:300]))
            page.expose_function("tool", call)
            page.route("http://localhost/host", lambda route: route.fulfill(content_type="text/html", body=HOST))
            page.goto("http://localhost/host")
            page.locator("iframe").evaluate("(el, html)=>el.srcdoc=html", resource["text"])
            frame = page.frame_locator("iframe")
            frame.get_by_text(sample["title"]).wait_for()
            for width in [320,390,800]:
                page.locator("iframe").evaluate("(el,w)=>{el.width=w;el.height=530}", width)
                assert frame.locator("body").evaluate("()=>document.documentElement.scrollWidth<=innerWidth")
            frame.get_by_text("保留する").click()
            frame.get_by_text("保留にしました", exact=False).wait_for()
            frame.get_by_text("PBIにする").click()
            frame.get_by_text("開発は未着手です", exact=False).wait_for()
            b.close()
    finally:
        stop()
    start()
    try:
        assert call("relay_inbox", {})["structuredContent"]["items"] == [dict(sample, version=3, status="pbi")]
    finally:
        stop()
    with closing(sqlite3.connect(db)) as c:
        assert c.execute("SELECT kind FROM relay_events ORDER BY seq").fetchall() == [
            ("CandidateProposed",), ("CandidateDeferred",), ("CandidateAdopted",)]
    print("PASS: stdio, embedded MCP App, defer, adopt, restart, replay")
