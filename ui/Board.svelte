<script lang="ts">
  import { App } from '@modelcontextprotocol/ext-apps'
  import { onMount } from 'svelte'
  import Product from './Product.svelte'
  import Continuity, {type Saved} from './Continuity.svelte'

  type Item = {id:string; title:string; outcome:string; criterion:string; status:'candidate'|'deferred'|'pbi'; version:number}
  const local = location.hostname==='127.0.0.1' && location.pathname.startsWith('/jamlow/') && window===parent
  const app = new App({name:'Jamlow',version:'0.1.0'})
  let saved = $state<Saved>()
  const states = {candidate:'PBI候補', deferred:'保留', pbi:'PBI'}
  let items = $state<Item[]>([])
  let tab = $state<Item['status']>('candidate')
  let busy = $state(true)
  let message = $state('接続中…')

  function display(result: {structuredContent?:unknown; isError?:boolean}) {
    if(!result.isError && typeof (result.structuredContent as Saved)?.revision==='number'){
      saved=result.structuredContent as Saved
      return
    }
    const board = result.structuredContent as {items:Item[]}
    if (result.isError || !Array.isArray(board?.items)) {
      message = '変更を確認できません。更新して最新の状態を確認してください。'
      return
    }
    items = board.items
    message = ''
  }
  onMount(() => {
    if(local) return
    app.ontoolresult = result => {display(result); busy=false}
    app.connect().catch(()=>{message='MCP Apps に対応したチャットから開いてください。'})
  })
  async function run(item?:Item, action?:'adopt'|'defer'){
    if(busy) return
    busy = true
    try{
      const result = await app.callServerTool(item ?
        {name:'relay_decide', arguments:{id:item.id,version:item.version,action}} :
        {name:'relay_inbox',arguments:{}})
      display(result)
      if(item && !message){
        const current = items.find(row=>row.id===item.id)
        if(current){
          tab=current.status
          message=tab==='pbi'?'PBIに登録しました。開発は未着手です。':'保留にしました。後で見直せます。'
        }
      }
    }catch{ message='通信が中断されました。更新して結果を確認してください。' }
    finally{busy=false}
  }
</script>
{#if local && location.search==='?backlog'}
  <Product/>
{:else if local || saved}
  <Continuity {saved} {local} {app}/>
{:else}
<header><strong>Relay</strong> 個人用<button disabled={busy} onclick={()=>run()}>↻ 更新</button></header>
<nav>
  {#each Object.entries(states) as [state,label]}
    <button aria-pressed={tab===state} onclick={()=>tab=state as Item['status']}>{label}　{items.filter(i=>i.status===state).length}</button>
  {/each}
</nav>
<div role="status">{message}</div>
{#each items.filter(i=>i.status===tab) as item (item.id)}
  <article>
    <small>{item.id}　/　第{item.version}版</small>
    <h2>{item.title}</h2>
    <p>{item.outcome}</p>
    <section><b>確かめ方</b>{item.criterion}</section>
    {#if tab!=='pbi'}
      <footer>
        {#if tab==='candidate'}<button disabled={busy} onclick={()=>run(item,'defer')}>保留する</button>{/if}
        <button class="primary" disabled={busy} onclick={()=>run(item,'adopt')}>PBIにする</button>
      </footer>
    {/if}
  </article>
{:else}
  {#if !busy}<p>{tab==='candidate'?'候補はありません。チャットで次の案を相談できます。':'ここにはまだ項目がありません。'}</p>{/if}
{/each}
{/if}
<style>
  :global(body){margin:0 auto;padding:12px;max-width:600px;background:#faf8f1;color:#183930;font:15px/1.65 system-ui,sans-serif;overflow-wrap:anywhere}
  header,nav,footer{display:flex;align-items:center;gap:6px}
  header{color:#57695e;font-size:13px;margin-bottom:8px}
  strong{font:bold 24px Georgia;color:#155344}
  header button{margin-left:auto}
  button{background:transparent;color:#175948;font:inherit;font-weight:650;border:0;border-radius:11px;min-height:44px;cursor:pointer}
  button:disabled{opacity:.55}
  nav{background:#e9efe6;border-radius:14px;padding:4px;gap:2px}
  nav button{flex:1;font-size:13px;padding:2px}
  button[aria-pressed=true]{background:white;box-shadow:0 2px 6px #193e3415}
  article{background:white;padding:16px;border:1px solid #dbe2d5;border-radius:19px;margin-top:12px}
  h2{font-size:19px;margin:5px 0}
  p{margin:8px 0 12px}
  small{color:#53675c}
  section{background:#faf3e2;padding:12px;border-radius:12px}
  b{display:block;color:#764423;font-size:13px}
  footer{margin-top:14px}
  footer button{flex:1}
  .primary{background:#155e4b;color:white;flex:2}
  div:not(:empty){padding:10px;color:#165446}
</style>
