const assert=require('node:assert/strict'), vm=require('node:vm')
const html=require('node:fs').readFileSync(require('node:path').join(__dirname,'../../../03-Demo/Jamlow/index.html'),'utf8')
const ctx={versions:[ [{}] ],activePlan:[],productReasons:[],enter(){},productLive(){},$:()=>({}),button:()=>'',markPosition:false}
for(const name of ['positionDemo','bigPosition'])
 vm.runInNewContext(html.match(new RegExp('function '+name+'\\([^]*?\\n}'))[0],ctx)
ctx.positionDemo()
assert.equal(ctx.activePlan[0],1)
function click(k,seq){
 ctx.bigPosition(k)
 assert.equal(ctx.activePlan[0],k)
 return {item:'JL-06',version:3,seq,selection:ctx.versions[0][0].opts[k][0]}
}
const a=click(0,1),b=click(1,2),clear={...b,seq:3,selection:null}
ctx.bigPosition()
assert.equal(ctx.activePlan[0],1)
console.log('HTML OK',a.selection,b.selection)
for(const [name,events,last,ordered] of [
 ['change',[a,b],b,b],['clear',[a,b,clear],clear,clear],
 ['late',[b,a],a,b],['late after clear',[clear,b],b,clear],
 ['before B arrives',[a],a,a]]){
 const newest=events.reduce((x,y)=>x.seq>y.seq?x:y)
 assert.equal(events.at(-1),last);assert.equal(newest,ordered)
 console.log(name,last.selection,newest.selection)
}
