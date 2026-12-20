const assert = require('node:assert/strict');
const {toKit,toWeb3,decodeOwned} = require(process.argv[2]);
const {instruction, decodeInstruction,decode_out} = require(process.argv[3]);
const args={op:10n,a:8n,b:2n,c:3n,d:1n,e:3n,f:0n,g:0n,h:0n,i:0n};
const ix=instruction('program',{out:'state'},args);
class Key {constructor(s) {this.value=s}}
const web=toWeb3(ix,Key,b=>Buffer.from(b));
assert.deepEqual(decodeInstruction(web.data),args);
assert.equal(web.keys[0].pubkey.value,'state');
const keys=[0,1,2,3].map(i=>({pubkey:String(i),isSigner:!!(i&2),isWritable:!!(i&1)}));
const kit=toKit({...ix,keys},s=>s);
assert.deepEqual(kit.accounts.map(x=>x.role),[0,1,2,3]);
ix.data.fill(0);
assert.deepEqual(decodeInstruction(kit.data),args);
const expected={address:'state',owner:'program'};
const account={...expected,data:new Uint8Array(48)};
assert.equal(decodeOwned(expected,account,decode_out).status,0n);
for(const bad of [null,{...account,address:'other'},{...account,owner:'other'}])
  assert.throws(()=>decodeOwned(expected,bad,decode_out));
