import assert from 'node:assert/strict'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const source=readFileSync(new URL('../../../03-Demo/Jamlow/index.html',import.meta.url))
assert.equal(createHash('sha256').update(source.toString('utf8').replaceAll('\r\n','\n')).digest('hex'),'0e73c7b5ec757abb1c83efe2b76cacee6ed0ab2c5a0efecb9431eb1bf247a309')
const schema={item:['JL-06'],version:[3],op:['placeBack'],position:['right','left']}
const button='<button class="mockBtn returnFocus">← 項目に戻る</button>'
const heading='<b>完成イメージ</b>'
const css='body{margin:0;font-family:sans-serif}button{font:inherit;border-radius:10px}.sampleBar{display:flex;align-items:center;justify-content:space-between;gap:9px}.sampleBar .mockBtn{background:white;border:2px solid #07594f;color:#07594f}.contextual .sampleBar{padding:14px 18px;flex-wrap:wrap;border-bottom:1px solid #d4e2dc;background:#f4f8f6}.contextual .sampleBar .returnFocus{font-size:14px;padding:7px 10px}.contextual .leading{justify-content:flex-start;gap:18px}'
function render(x){
 if(!x || typeof x!=='object'||Array.isArray(x)||Object.keys(x).length!==4||
 Object.entries(schema).some(([k,v])=>!Object.hasOwn(x,k)||!v.includes(x[k])))throw new TypeError('schema')
 const left=x.position==='left'
 return '<!doctype html><html lang="ja"><meta charset="utf-8"><title>JL-06</title><style>'+css+'</style><body class="contextual"><header class="sampleBar'+(left?' leading':'')+'">'+(left?button+heading:heading+button)+'</header></body></html>'
}
const base={item:'JL-06',version:3,op:'placeBack',position:'right'}
const files=['right','left'].map(position=>{
 const input={...base,position},html=render(input)
 assert.equal(html,render(JSON.parse(JSON.stringify(input))))
 assert.ok(html.includes(position==='right'?heading+button:button+heading))
 writeFileSync(position+'.html',html)
 assert.equal(readFileSync(position+'.html','utf8'),html)
 return html
})
assert.equal(files[1].replace('sampleBar leading','sampleBar').replace(button+heading,heading+button),files[0])
const bad=[{op:'delete'},{position:'center'},{position:['left']},{version:'3'},{version:4},{item:'JL-01'},{color:'red'},{label:'戻る'}].map(p=>({...base,...p}))
bad.push(null,[],{op:'placeBack'})
for(const x of bad)assert.throws(()=>render(x),{name:'TypeError',message:'schema'})
console.log('PASS 2 renders, repeat, placement-only diff, rejected',bad.length)
