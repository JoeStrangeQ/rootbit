const assert = require('node:assert/strict');
const fs = require('node:fs');
const sdk = require(process.argv[2]);
assert.deepEqual(sdk.idl, require('./finance.json'));
const fields = sdk.idl.inputs.map(x => x.name);
const ops = new Array(14).fill(0);
for (const line of fs.readFileSync(process.argv[3], 'utf8').trim().split('\n')) {
  const row = line.split(',').map(BigInt);
  const args = Object.fromEntries(fields.map((key,i)=>[key,row[i+1]]));
  const ix = sdk.instruction('program',{out:'state'},args);
  assert.deepEqual(sdk.decodeInstruction(ix.data),args);
  assert.deepEqual(ix.keys,[{pubkey:'state',isSigner:false,isWritable:true}]);
  const account = Buffer.alloc(51);
  row.slice(11).forEach((x,i)=>account.writeBigUInt64LE(x,3+8*i));
  const {status,p,q,r,s,t} = sdk.decode_out(account.subarray(3));
  assert.deepEqual([status,p,q,r,s,t],row.slice(11));
  ops[Number(args.op)-1]++;
}
assert.deepEqual(ops,new Array(14).fill(10000));
assert.throws(()=>sdk.decode_out(new Uint8Array(47)),RangeError);
assert.throws(()=>sdk.decodeInstruction(new Uint8Array(81)),RangeError);
