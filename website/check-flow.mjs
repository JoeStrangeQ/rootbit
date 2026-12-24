import assert from 'node:assert/strict'
import {readFile, readdir, stat} from 'node:fs/promises'

const read = name => readFile('../docs/'+name,'utf8')
const symbols = await read('flow.svg')
const routes = (await readdir('../docs',{recursive:true})).filter(file => file==='index.html'||file.endsWith('/index.html'))
for (const file of routes) {
  const html = await read(file)
  for (const asset of ['flow.css','flow.js']) {
    assert.equal(html.split('="/'+asset+'"').length,2,file+' must load '+asset+' once')
  }
  const ids = [...html.matchAll(/href="\/flow\.svg#([\w-]+)"/g)]
  assert(ids.length, file+' needs a section illustration')
  for (const [,id] of ids) assert(symbols.includes('<symbol id="'+id+'"'),file+' references '+id)
}
const home = await read('index.html')
for (const id of ['journey','motion','explore','navigation','finder']) {
  assert.equal(home.split('id="'+id+'"').length,2,'Missing or duplicated '+id)
}
const worker=await read('compiler.js')
assert(!worker.includes('https://') && worker.includes('./playground/wasm/'))
const runtime='playground/wasm/'
assert.equal(JSON.parse(await read(runtime+'pyodide-lock.json')).info.version,'0.27.7')
for (const file of ['pyodide.js','pyodide.asm.js','python_stdlib.zip','pyodide.asm.wasm','compiler.zip','PYODIDE.txt','CPYTHON.txt']) {
  const {size}=await stat('../docs/'+runtime+file)
  assert(size>0,file)
}
console.log('Flow assets verified on '+routes.length+' pages')
