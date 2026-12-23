<script lang="ts">
 import {onMount} from 'svelte'
 type Item={id:string;title:string;outcome:string;context?:string;preview?:string;criterion:string;question?:string;version:number;status:'candidate'|'deferred'|'pbi'}
 const labels={candidate:'候補',deferred:'保留',pbi:'採用済み'}
 let items=$state<Item[]>([]), selected=$state(''), busy=$state(false), message=$state(''), tab=$state(0)
 let current=$derived(items.find(i=>i.id===selected)??items[0])
 async function request(path='backlog',data?:object){
   if(busy)return
   busy=true
   try{
     const r=await fetch(path,data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{})
     if(!r.ok)throw Error()
     const board=await r.json()
     if(selected!==(board.selected??''))tab=0
     items=board.items
     selected=board.selected??''
     if(data)message=path==='pick'?'次の相談で参照できます。':current?.status==='pbi'?'採用しました。開発は未着手です。':'保留しました。'
   }catch{message='保存状態を確認できません。再読み込みしてください。'}
   finally{busy=false}
 }
 onMount(()=>{
   request()
   const timer=setInterval(()=>{if(!document.hidden)request()},3500)
   return ()=>clearInterval(timer)
 })
 function decide(action:string){
   if(current)request('decide',{id:current.id,version:current.version,action})
 }
</script>
<header><strong>Jamlow<span>.</span></strong><a href="./">前の対話を開く →</a></header>
<section>
 <svg viewBox="0 0 980 120" preserveAspectRatio="none" aria-hidden="true">
  <path fill="#facd84" d="M0 75Q100 25 254 112T678 98T980 52V120H0"/>
  <path fill="#a5cdb7" d="M0 57Q146 123 412 107T760 111L980 70V120H0"/>
  <path fill="#24584c" d="M0 86Q70 62 230 120H0M980 82Q910 66 780 120H980"/>
 </svg>
 <svg class="bubble" viewBox="0 0 130 95" aria-hidden="true">
  <g transform="rotate(-8 45 38)"><path fill="#09594e" d="M9 8H80Q88 8 88 16V57Q88 65 80 65H29L12 81V65Q2 65 2 56V16Q2 8 9 8"/><path stroke="#fff0d2" stroke-width="6" stroke-linecap="round" d="M17 25H68M17 39H46"/></g>
  <g transform="rotate(8 90 55)"><path fill="#bb4924" d="M62 32H115Q125 32 125 42V68Q125 76 116 76V90L99 76H62Q53 76 53 68V42Q53 32 62 32"/><path d="M71 54h36" stroke="white" stroke-width="8" stroke-linecap="round" stroke-dasharray="0 17"/></g>
 </svg>
 <small>今のプロダクトゴール</small>
 <h1>対話でプロダクトと作り方を育て、<br/>次の会話を前回の続きから始める。</h1>
</section>
<main>
 <aside>
  <h2>プロダクトバックログ</h2>
  <nav aria-label="項目一覧">
   {#each items as item (item.id)}
    <button disabled={busy} aria-pressed={current===item} onclick={()=>request('pick',{id:item.id})}>
     <small>{item.id}　{labels[item.status]}</small>{item.title}
    </button>
   {/each}
  </nav>
 </aside>
 <article>
 {#if current}
  <div class="row"><small>{current.id}　／　{labels[current.status]}</small>
  {#if !selected}<button disabled={busy} onclick={()=>request('pick',{id:current.id})}>この項目を選ぶ</button>{/if}</div>
  <h2>{current.title}</h2>
  <div class="tabs">
   {#each ['概要','完成イメージ','受け入れ条件'] as name,i}
    <button aria-pressed={tab===i} onclick={()=>tab=i}>{name}</button>
   {/each}
  </div>
  <div class="body">
  {#if tab===0}
   {#if current.context}<div class="scene"><b>対話のきっかけ</b>{current.context}</div>{/if}
   <b>届けたい価値</b>{current.outcome}
   {#if current.question}<div class="question"><b>次に考えたいこと</b>{current.question}</div>{/if}
  {:else if tab===1}
   <b>こんなふうに使えるようにする案です</b>
   <div class="scene">{current.preview||current.outcome}</div>
  {:else}
   <b>この案で確かめたい動き</b>
   {#each current.criterion.split('。').filter(Boolean) as line}
    <p>{line}。</p>
   {/each}
  {/if}
  </div>
  <footer>
   <small role="status">{message||'選択だけでは採用されません。'}</small>
   {#if current.status==='candidate'}<button disabled={busy} onclick={()=>decide('defer')}>保留する</button>{/if}
   {#if current.status!=='pbi'}<button class="primary" disabled={busy} onclick={()=>decide('adopt')}>採用する</button>{/if}
  </footer>
 {:else}
  <p>{message||(busy?'読み込み中…':'候補はまだありません。')}</p>
 {/if}
 </article>
</main>
<style>
 :global(body:has(.bubble)){max-width:1050px;background:#f7f8f4;color:#183736}
 header,.row,footer,.tabs{display:flex;align-items:center;gap:8px}
 header,.row{justify-content:space-between}
 strong{font:bold 28px Georgia;color:#07594f}
 span,section small,.question b{color:#9b3816}
 a,b{color:#07594f}
 section{margin:10px 0;position:relative;isolation:isolate;background:#fff0d6;text-align:center;border-radius:16px;overflow:hidden;padding:12px 4px 21px}
 svg{position:absolute;inset:0;width:100%;height:100%;z-index:-1}
 .bubble{width:14%;left:5%}
 h1,h2{margin:0;font-size:20px;line-height:1.45}
 main{display:grid;grid-template-columns:33% minmax(0,1fr);border:1px solid #d5e2dc;border-radius:17px;overflow:hidden;background:white;height:clamp(450px,calc(100dvh - 205px),720px)}
 aside{background:#f3f7f4;padding:16px;overflow:auto;border-right:1px solid #d5e2dc}
 aside h2{font-size:16px;margin:4px 0 16px}
 button{font:inherit;color:#084e46;background:white;border:1px solid #96b6ad;border-radius:10px;cursor:pointer;font-weight:600;font-size:14px;padding:8px 13px}
 nav button{text-align:left;width:100%;margin-bottom:8px;border:2px solid transparent;padding:12px}
 button:hover{background:#e4f1ec}
 nav button[aria-pressed=true]{border-color:#07594f;background:#e0f3ec}
 small{font-size:13px;color:#405e58}
 nav small{display:block;font-weight:400;margin-bottom:4px}
 article{padding:20px 22px 12px;display:flex;flex-direction:column;min-height:0}
 .row{min-height:36px}
 .row button{padding:4px 10px;font-size:13px}
 .tabs{border-radius:12px;background:#edf3ef;padding:4px;margin:15px 0 4px;gap:2px}
 .tabs button{flex:1;border:0;background:transparent;padding:8px 1px}
 .primary,.tabs button[aria-pressed=true]{background:#07594f;color:white}
 .body{overflow:auto;flex:1;line-height:1.8;padding:14px 2px}
 b{display:block;font-size:14px;margin-bottom:5px}
 .scene,.question,p{background:#e8f4ef;border-radius:12px;padding:15px 18px;margin:0 0 17px;white-space:pre-line}
 .question{margin-top:18px;background:#fff3df}
 p{margin:10px 0}
 footer{border-top:1px solid #d5e2dc;padding-top:12px;flex-wrap:wrap}
 footer small{margin-right:auto}
 @media(max-width:720px){
 main{display:flex;flex-direction:column;height:calc(100dvh - 160px);min-height:460px}
 aside{padding:8px;flex:none}
 aside h2,.bubble{display:none}
 nav{display:flex;gap:6px;overflow-x:auto}
 nav button{width:200px;flex:none;margin:0;padding:6px;font-size:13px}
 section{padding:4px 0 14px}
 article{padding:8px 12px;flex:1}
 h1,h2{font-size:16px}
 .tabs{margin:7px 0 0}
 .tabs button,footer small{font-size:12px}
 footer{padding-top:5px;gap:4px}
 footer small{width:100%}
 }
</style>
