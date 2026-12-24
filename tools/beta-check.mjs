import assert from 'node:assert/strict'
import {csv,header,metrics,reviewed,report,title} from '../docs/beta/cli/results.mjs'
const row='Linux,3.10,4.1.0.dev2,wheel,299.999,1,0,0,'
const failure='Windows,3.13,4.1.0.dev2,wheel,70,0,1,1,install'
assert.equal(csv(header+'\r\n'+row+'\r\n'),row)
for(const invalid of [row+'bad',row.replace('299.999','-1'),row.replace('dev2','dev1'),failure.replace('install',''),row+'\n'+row]){
  assert.throws(()=>csv(header+'\n'+invalid))
}
const {body,approval}=await report(row,'9','some','cli')
const issue={number:1,user:{type:'User',id:55},labels:[{name:'d01-reviewed'}],title,body}
const owner={user:{id:225593775},body:approval}
const approve=async()=>[owner]
assert.equal((await reviewed([issue,issue],approve)).length,1)
assert.equal((await reviewed([issue],async()=>[{...owner,user:{id:55}}])).length,0)
for(const changed of [{body:body.replace('9/10','8/10')},{labels:[]},{pull_request:{}},{body:'invalid'}]){
  assert.equal((await reviewed([{...issue,...changed}],approve)).length,0)
}
const fail=await report(failure,'5','new','guide')
const incomplete=await reviewed([{...issue,body:fail.body}],async()=>[{...owner,body:fail.approval}])
assert.equal(incomplete.length,1)
const success={success:1,seconds:299.999,help:0,rating:9}
const rows=[...Array(7).fill(success),{...success,seconds:300},{...success,help:1},...incomplete]
assert.deepEqual(metrics(rows).map(m=>m.value),[90,80,80,8.6])
assert(metrics([]).every(m=>m.value===null))
console.log('D01 sample fixtures passed. No responses written.')
assert.equal(csv(header+'\n'+row.replace('dev2','dev6')),row.replace('dev2','dev6'))
