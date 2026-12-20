import {type Mut,type u64,require} from "typesol";
/** @discriminator 0x2a00000000000000 */
export interface Cell { a:u64; b:u64; c:u64; d:u64; }
/** @discriminator 0x01 */
export function run(cell:Mut<Cell>,op:u64,x:u64,y:u64,z:u64):void {
const a=cell.a;const b=cell.b;const c=cell.c;const d=cell.d;
require(x>0n,"guard");
require(op<3n,"guard");
require(x<=1000000n,"guard");
require(y<=1000000n,"guard");
require(z<=1000000n,"guard");
require(a<=1000000n,"guard");
require(b<=1000000n,"guard");
require(c<=1000000n,"guard");
require(d<=1000000n,"guard");
if (op===0n){
require(z>=c,"guard");
const w=a*(z-c)/1000n;
cell.a=a+x;
cell.b=b+w;
cell.c=z;
}
else if (op===1n){
require(z>=c,"guard");
require(a>=x,"guard");
const w=a*(z-c)/1000n;
cell.a=a-x;
cell.b=b+w;
cell.c=z;
}
else {
require(z>=c,"guard");
const w=b+a*(z-c)/1000n;
require(w>=x,"guard");
require(d>=x,"guard");
cell.b=w-x;
cell.c=z;
cell.d=d-x;
}
}
