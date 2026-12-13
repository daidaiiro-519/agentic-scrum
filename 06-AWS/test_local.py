"""Python 3.10+, standard library only. Run inside 06-AWS. Does not contact AWS."""
import json
import os
import sys
import textwrap
from pathlib import Path
from unittest.mock import Mock, patch

source = Path(__file__).with_name('agentic-scrum.yaml').read_text(encoding='utf-8')
code = textwrap.dedent(source.split('ZipFile: |\n',1)[1].split('\n  Integration:',1)[0])
url = 'https://example.invalid/mcp'
claims = dict(client_id='first',token_use='access',aud=url,scope='openid relay/inbox.read')
mock = Mock()
mock.client.return_value.query.return_value = {'Items':[{'sk':{'S':'PBI 12'},'title':{'S':'テスト'}}]}
def run(env):
    ctx = {}
    exec(compile(code, 'index.py', 'exec'),ctx)
    def call(method='ping',params=None,user=None,path='/mcp',verb='POST',notify=False):
        req = dict(jsonrpc='2.0',method=method,params=params or {})
        if not notify: req['id']=1
        event = {'rawPath':path,'body':json.dumps(req),'headers':{'content-type':'application/json'},
                 'requestContext':{'http':{'method':verb},'authorizer':{'jwt':{'claims':user or {}}}}}
        r = ctx['handler'](event,None)
        return r['statusCode'],json.loads(r['body'] or '{}')
    tool = {'name':'relay_inbox'}
    if env=='Sample':
        assert call('initialize')[1]['result']['capabilities']=={'tools':{},'resources':{}}
        assert call('notifications/initialized',notify=True)[0]==202
        uri=call('tools/list')[1]['result']['tools'][0]['_meta']['ui']['resourceUri']
        assert call('resources/list')[1]['result']['resources'][0]['uri']==uri
        assert 'ui/initialize' in call('resources/read',{'uri':uri})[1]['result']['contents'][0]['text']
        data=call('tools/call',tool)[1]['result']['structuredContent']
        assert data['sample'] and len(data['items'])==2
        assert 'error' in call('tools/call',{'name':'approve'})[1]
        mock.client.assert_not_called()
    else:
        assert call(path='/.well-known/oauth-protected-resource/mcp',verb='GET')[1]['resource']==url
        for user in [{},dict(claims,token_use='id'),dict(claims,client_id='unknown'),
                     dict(claims,aud='other'),dict(claims,scope='openid')]:
            assert call('tools/call',tool,user)[0]==403
        mock.client.assert_not_called()
        data=call('tools/call',tool,claims)[1]['result']['structuredContent']
        assert not data['sample'] and data['items'][0]['id']=='PBI 12'
        mock.client.return_value.query.assert_called_once()
    assert call(verb='GET')[0]==405
    print(env, 'OK')

if __name__=='__main__':
    for mode in ['Sample','Team']:
        with patch.dict(os.environ,MODE=mode,TABLE='test',CLIENT1='first',CLIENT2='',ISSUER='https://example.invalid',ENDPOINT=url),patch.dict(sys.modules,boto3=mock):
            run(mode)
