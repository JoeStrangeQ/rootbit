import {type Mut,type u64,require} from "typesol";
/** @discriminator 0x2a00000000000000 */
export interface Cell { a:u64; b:u64; c:u64; d:u64; }
/** @discriminator 0x01 */
export function run(cell:Mut<Cell>,op:u64,x:u64,y:u64,z:u64):void {
const a=cell.a;const b=cell.b;const c=cell.c;const d=cell.d;
require(x>0n,"guard");
require(op<2n,"guard");
require(x<=1000000n,"guard");
require(y<=1000000n,"guard");
require(z<=1000000n,"guard");
require(a<=1000000n,"guard");
require(b<=1000000n,"guard");
require(c<=1000000n,"guard");
require(d<=1000000n,"guard");
if (op===0n){
require(a>0n,"guard");
require(b>0n,"guard");
require(y>0n,"guard");
const q=x*9970n;
const w=b*q/(a*10000n+q);
require(w>=y,"guard");
cell.a=a+x;
cell.b=b-w;
cell.c=c+x*30n/10000n;
}
else {
require(a>0n,"guard");
require(b>0n,"guard");
require(y>0n,"guard");
const q=x*9970n;
const w=a*q/(b*10000n+q);
require(w>=y,"guard");
cell.a=a-w;
cell.b=b+x;
cell.d=d+x*30n/10000n;
}
}
