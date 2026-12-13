import json,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
script=" ".join(Path('probe.cjs').read_text().splitlines())
Path('argument.txt').write_text(script)
for advertised in (False,True):
 p=subprocess.Popen(['node','-e',script],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
 def call(m,**params):
  print(json.dumps(dict(id=1,jsonrpc='2.0',method=m,params=params)),file=p.stdin,flush=True)
  return json.loads(p.stdout.readline())['result']
 call('initialize',protocolVersion='2025-11-25',capabilities={'extensions':{'io.modelcontextprotocol/ui':{}}} if advertised else {})
 print('{"jsonrpc":"2.0","method":"notifications/initialized"}',file=p.stdin)
 t=call('tools/list')['tools'][0]
 data=call('tools/call',name=t['name'],arguments={})
 assert data['structuredContent']['advertised']==advertised
 ui=call('resources/read',uri=t['_meta']['ui']['resourceUri'])['contents'][0]
 print(data['content'],ui['mimeType'])
 p.terminate()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 page=b.new_page(offline=True,viewport={'width':510,'height':260})
 page.set_default_timeout(3000)
 page.set_content("""<meta charset="utf-8"><div style="font:14px system-ui">模擬ホストでのテスト（GitHub.com の画面ではありません）</div><iframe style="width:100%;height:230px;border:none" sandbox="allow-scripts"></iframe><script>
 addEventListener('message',e=>{
 const send=v=>e.source.postMessage({jsonrpc:'2.0',...v},'*');
 if(e.data.method==='ui/initialize')send({id:1,result:{protocolVersion:'2026-01-26'}});
 if(e.data.method==='ui/notifications/initialized')send({method:'ui/notifications/tool-result',params:window.data});
 })
 </script>""")
 page.evaluate('([html,d])=>{window.data=d;document.querySelector("iframe").srcdoc=html}',[ui['text'],data])
 f=page.frame_locator('iframe')
 f.get_by_text('BEAN-27').wait_for()
 f.get_by_role('button').click()
 f.get_by_text('1,600円 → 1,800円（＋200円）').wait_for()
 page.screenshot(path='mock.png')
 print('PASS')
 b.close()
