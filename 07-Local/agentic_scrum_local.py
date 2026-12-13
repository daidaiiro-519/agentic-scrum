"""Local-only, read-only MCP Apps prototype. Python 3.10+ standard library."""
import argparse
from datetime import datetime, timezone
import json
import sqlite3
import sys
from pathlib import Path

URI = 'ui://relay/local-inbox-v1.html'
MIME = 'text/html;profile=mcp-app'
RESOURCE = {'uri': URI, 'name': 'Agentic Scrum Local Inbox', 'mimeType': MIME}
HTML = Path(__file__).with_name('inbox.html').read_text(encoding='utf-8')
TOOL = {
    'name': 'relay_inbox', 'title': 'Agentic Scrum Local Inbox',
    'description': 'Read the first 20 pending items from the local Agentic Scrum demo database.',
    'inputSchema': {'type': 'object', 'properties': {}, 'additionalProperties': False},
    'annotations': {'readOnlyHint': True, 'destructiveHint': False, 'openWorldHint': False},
    '_meta': {'ui': {'resourceUri': URI}, 'openai/outputTemplate': URI,
              'openai/ui': {'preferredModelDisplayMode': 'inline'}},
}
EXAMPLES = [('PBI 01','いつもの豆を再購入','前回1,600円、今回1,800円。追加前に差額に気づけますか？'),
            ('候補 03','ギフトにメッセージを添える','注文時に短い言葉を添えられる試作を検討します。')]


def prepare(path):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    db = sqlite3.connect(path, timeout=5)
    try:
        db.execute('BEGIN IMMEDIATE')
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='relay_inbox'").fetchone():
            db.execute('CREATE TABLE relay_inbox (id TEXT PRIMARY KEY, title TEXT NOT NULL, note TEXT NOT NULL)')
            db.executemany('INSERT INTO relay_inbox VALUES (?,?,?)', EXAMPLES)
        db.commit()
    finally:
        db.close()


def read(path):
    db = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        items = [dict(r) for r in db.execute('SELECT id,title,note FROM relay_inbox ORDER BY id LIMIT 21')]
    finally:
        db.close()
    return {'items': items[:20], 'more': len(items)>20, 'sample': True}


def dispatch(msg, path):
    reply = {'jsonrpc': '2.0','id': None}
    def error(code, label):
        return dict(reply, error={'code':code,'message':label})
    if not isinstance(msg,dict) or msg.get('jsonrpc')!='2.0':
        return error(-32600,'Invalid request')
    if 'id' not in msg or 'method' not in msg:
        return None
    reply['id'] = msg['id']
    method, params = msg['method'], msg.get('params',{})
    if not isinstance(params,dict):
        return error(-32602,'Invalid parameters')
    if method=='initialize':
        v = params.get('protocolVersion')
        result = {'protocolVersion':v if v in ('2024-11-05','2025-03-26','2025-06-18','2025-11-25') else '2025-11-25',
                  'serverInfo':{'name':'agentic-scrum-local','version':'0.2.0'},
                  'capabilities':{'resources':{},'tools':{}}}
    elif method=='ping':
        result = {}
    elif method=='tools/list':
        result = {'tools':[TOOL]}
    elif method=='resources/list':
        result = {'resources':[RESOURCE]}
    elif method=='resources/templates/list':
        result = {'resourceTemplates':[]}
    elif method=='resources/read':
        if params.get('uri')!=URI:
            return error(-32002,'Unknown resource')
        result = {'contents':[{'uri':URI,'mimeType':MIME,'text':HTML}]}
    elif method=='tools/call':
        if params.get('name')!='relay_inbox' or params.get('arguments',{})!={}:
            return error(-32602,'Unknown tool or arguments')
        try:
            data = read(path)
        except sqlite3.Error:
            return error(-32603,'SQLite read failed')
        lines = ['Agentic Scrum Local ｜ 確認待ち']+[row['id']+'　'+row['title'] for row in data['items']]
        result = {'structuredContent':data,'content':[{'type':'text','text':'\n'.join(lines)}]}
    else:
        return error(-32601,'Method not found')
    return dict(reply, result=result)


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--db',type=Path,default=Path.home()/'.relay-local-demo'/'relay.sqlite3')
    args.add_argument('--check',action='store_true')
    args.add_argument('--trace',action='store_true',help='Log method names only, next to the demo DB.')
    opts = args.parse_args()
    path = opts.db.expanduser().resolve()
    prepare(path)
    if opts.check:
        print('SQLite:',path,'Items:',len(read(path)['items']))
        return
    for line in sys.stdin.buffer:
        try:
            msg = json.loads(line)
            result = dispatch(msg,path)
            if opts.trace and isinstance(msg,dict) and msg.get('method') in (
                    'initialize','tools/list','resources/list','tools/call','resources/read'):
                status = 'ok' if result and 'result' in result else 'error'
                try:
                    with path.with_name(path.name+'.trace.log').open('a',encoding='utf-8') as log:
                        print(datetime.now(timezone.utc).isoformat(),msg['method'],status,file=log)
                except OSError:
                    print('Agentic Scrum trace could not be saved.',file=sys.stderr)
        except (ValueError, RecursionError):
            result = {'jsonrpc':'2.0','id':None,'error':{'code':-32700,'message':'Parse error'}}
        if result is not None:
            print(json.dumps(result,ensure_ascii=True,separators=(',',':')),flush=True)


if __name__=='__main__':
    main()
