<script module lang="ts">
  export type Saved = {
    revision:number
    focus:'product'|'harness'|'none'|''
    note?:{item:string;title:string;decision:string;next:string;harness?:string}
  }
</script>
<script lang="ts">
  import type {App} from '@modelcontextprotocol/ext-apps'
  import {onMount} from 'svelte'
  let {local,app,saved}:{local:boolean;app:App;saved?:Saved}=$props()
  let current=$state<Saved>()
  let busy=$state(false)
  let status=$state('')
  let note=$derived(current?.note)
  function show(data:Saved){
    if(!data || !Number.isInteger(data.revision)) throw Error()
    if(!current || current.revision<data.revision) current=data
  }
  $effect(()=>{if(saved)show(saved)})
  async function call(name:'resume'|'focus',args:Record<string,unknown>={}){
    if(local){
      const response=await fetch(name,name==='resume'?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(args)})
      if(!response.ok)throw Error()
      return await response.json() as Saved
    }
    const result=await app.callServerTool({name:'jamlow_'+name,arguments:args})
    if(result.isError)throw Error()
    return result.structuredContent as Saved
  }
  async function refresh(){
    if(busy)return
    try{
      const next=await call('resume')
      if(!current || next.revision>current.revision)status=''
      show(next)
    }catch{status='接続を確認して、もう一度更新してください。'}
  }
  onMount(()=>{
    if(local){
      refresh()
      const timer=setInterval(()=>{if(!document.hidden)refresh()},3500)
      return ()=>clearInterval(timer)
    }
  })
  async function choose(focus:Saved['focus']){
    if(!current?.note || busy || current.focus===focus)return
    busy=true
    status='選択を保存中…'
    try{
      const next=await call('focus',{item:current.note.item,expected:current.revision,focus})
      show(next)
      status='選択を保存しました。'
      if(!local && next.revision===current.revision){
        try{
          await app.updateModelContext({structuredContent:{item:next.note?.item,revision:next.revision,focus:next.focus}})
        }catch{status='選択は保存済みです。会話には「前の続きから」と伝えてください。'}
      }
    }catch{
      try{show(await call('resume'));status='最新の記録を読み直しました。選択を確認してください。'}
      catch{status='保存を確認できません。更新して確認してください。'}
    }finally{busy=false}
  }
</script>

<main>
  <header><strong>Jamlow<span>.</span></strong>{#if local}<a href="?backlog">バックログ</a>{/if}<button onclick={refresh} disabled={busy}>↻ 更新</button></header>
  <div class="hero">
    <svg aria-hidden="true" viewBox="0 0 600 100" preserveAspectRatio="none">
      <path d="M0 51Q140 112 315 85T600 46V100H0" fill="#face88"/>
      <path d="M0 62Q110 81 302 86T600 63V100H0" fill="#a6ccb4"/>
      <path d="M0 72Q64 60 165 100H0M600 71Q550 64 440 100H600" fill="#255e51"/>
    </svg>
    <small>もっと、プロダクトの話をしよう。</small>
    <h1>前の対話の続きから</h1>
  </div>
  {#if note && current}
    <article>
      <div class="line"><small>{note.item}</small><small>第 {current.revision} 版</small></div>
      <h2>{note.title}</h2>
      <h3>前回の判断</h3>
      <p>{note.decision}</p>
      <section><h3>次に考えたいこと</h3>{note.next}</section>
      {#if note.harness}<aside><h3>AIが次に試す工夫</h3>{note.harness}</aside>{/if}
      <h3>次の対話で取り上げるのは？</h3>
      <nav aria-label="対話の対象">
        <button disabled={busy} aria-pressed={current.focus==='product'} onclick={()=>choose('product')}>プロダクト</button>
        {#if note.harness}<button disabled={busy} aria-pressed={current.focus==='harness'} onclick={()=>choose('harness')}>ハーネス</button>{/if}
        <button disabled={busy} aria-pressed={current.focus==='none'} onclick={()=>choose('none')}>指定なし</button>
      </nav>
      <small>選択しても、提案は採用されません。</small>
    </article>
  {:else if current}
    <p>まだ記録がありません。チャットで次に話したいことを伝えてください。</p>
  {/if}
  <footer role="status">{status || (local?'このPCのJamlowに保存・再開します。':'ローカルの記録を表示しています。')}</footer>
</main>
<style>
  main{overflow-wrap:anywhere;color:#163c3a}
  header,.line,nav{display:flex;align-items:center;justify-content:space-between;gap:5px}
  header{margin:0 2px 12px}
  strong{font:bold 29px Georgia,serif;color:#07594f}
  a{color:#07594f;font-size:14px;font-weight:600}
  span{color:#b34420}
  button{font:inherit;font-weight:600;color:#07594f;border-radius:10px;min-height:42px;padding:5px 12px;border:1px solid #83a59a;background:white;cursor:pointer}
  .hero{isolation:isolate;position:relative;overflow:hidden;text-align:center;background:#ffefcf;border-radius:16px;padding:16px 5px 25px}
  svg{position:absolute;inset:0;width:100%;height:100%;z-index:-1}
  small,footer{font-size:13px;color:#405f58}
  .hero small,section h3{color:#933716}
  h1,h2{font-size:21px;line-height:1.5;margin:4px 0}
  article{padding:clamp(14px,4vw,24px);background:white;border-radius:16px;border:1px solid #d5e2dc;margin:12px 0}
  h3{font-size:14px;color:#07594f;margin:18px 0 4px}
  p{margin:4px 0}
  section,aside{margin:14px 0;border-radius:12px;padding:14px 16px;background:#fff3df}
  aside{background:#e5f3ed}
  section h3,aside h3{margin:0 0 3px}
  nav{background:#edf3f0;border-radius:12px;padding:4px;margin:8px 0;flex-wrap:wrap}
  nav button{flex:1 0 auto;border:0;background:transparent;font-size:14px;padding:6px}
  button[aria-pressed=true]{background:#07594f;color:white}
  button:disabled{cursor:wait}
</style>
