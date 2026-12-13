const uri='ui://agentic-scrum/check-v1.html',mimeType='text/html;profile=mcp-app';
const name='scrum_probe',resource={uri,mimeType,name:'Inbox check'};
const text=`<!doctype html><meta charset="utf-8"><style>body{font:16px system-ui;color:#17364c;background:white;padding:16px;border:2px solid teal;border-radius:15px}button{color:white;background:teal;border:0;border-radius:8px;padding:9px;cursor:pointer}</style><b>Agentic Scrum · Inbox</b><p>再購入の試作</p><button disabled>差額を確認</button><p id="result">接続中</p><script>
const send=m=>parent.postMessage({jsonrpc:"2.0",...m},"*"),btn=document.querySelector("button"),out=document.querySelector("#result");
let ready=false;
addEventListener("message",e=>{
if(e.source!==parent||e.data?.jsonrpc!=="2.0")return;
const m=e.data;
if(m.id===1&&m.result&&!ready){ready=true;send({method:"ui/notifications/initialized",params:{}});out.textContent="データ待ち"}
if(ready&&m.method==="ui/notifications/tool-result"&&m.params?.structuredContent?.code==="BEAN-27"){out.textContent="BEAN-27";btn.disabled=false;btn.onclick=()=>out.textContent="1,600円 → 1,800円（＋200円）"}
});
send({id:1,method:"ui/initialize",params:{appInfo:{name:"Inbox",version:"1.0.0"},appCapabilities:{},protocolVersion:"2026-01-26"}});
</script>`;
let advertised=false;
function handle(method,p){
switch(method){
case 'initialize':advertised=!!p.capabilities?.extensions?.['io.modelcontextprotocol/ui'];return {protocolVersion:['2025-03-26','2025-06-18','2025-11-25'].includes(p.protocolVersion)?p.protocolVersion:'2025-11-25',serverInfo:{name,version:'1.0.0'},capabilities:{tools:{},resources:{}}};
case 'ping':return {};
case 'tools/list':return {tools:[{name,description:'Read fictional Inbox sample. No side effects.',inputSchema:{type:'object',properties:{},additionalProperties:false},annotations:{readOnlyHint:true,openWorldHint:false,destructiveHint:false},_meta:{ui:{resourceUri:uri}}}]};
case 'resources/list':return {resources:[resource]};
case 'resources/templates/list':return {resourceTemplates:[]};
case 'resources/read':if(p.uri===uri)return {contents:[{...resource,text}]};break;
case 'tools/call':if(p.name===name)return {content:[{type:'text',text:'BEAN-27 UI_ADVERTISED='+advertised}],structuredContent:{code:'BEAN-27',advertised}};break;
default:throw -32601;
}
throw -32602;
}
require('node:readline').createInterface({input:process.stdin}).on('line',line=>{
let id=null;
try{const m=JSON.parse(line);if(m.id==null)return;id=m.id;console.log(JSON.stringify({jsonrpc:'2.0',id,result:handle(m.method,m.params||{})}))}
catch(e){console.log(JSON.stringify({jsonrpc:'2.0',id,error:{code:typeof e==='number'?e:-32700,message:'Request failed'}}))}
});
