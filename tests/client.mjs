import assert from 'node:assert/strict';
import {encode,abi} from '../dist/swap.mjs';
assert.equal(abi.instructionBytes,24);
const input={tag:1,n:1000n,minimum:1776};
const buf=Buffer.from(encode(input));
assert.equal(buf.readBigUInt64LE(8),1000n);
assert.equal(buf.readBigUInt64LE(16),1776n);
for(const n of [undefined,-1,1.1,2**53,2n**64n])assert.throws(()=>encode({...input,n}));
