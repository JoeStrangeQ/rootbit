import {type Mut,type u64,require} from "typesol";
/** @discriminator 0x2a00000000000000 */
export interface Cell { a:u64; b:u64; c:u64; d:u64; }
/** @discriminator 0x01 */
export function run(cell:Mut<Cell>,op:u64,x:u64,y:u64,z:u64):void {
const a=cell.a;const b=cell.b;const c=cell.c;const d=cell.d;
require(x>0n,"guard");
require(op<5n,"guard");
require(x<=1000000n,"guard");
require(y<=1000000n,"guard");
require(z<=1000000n,"guard");
require(a<=1000000n,"guard");
require(b<=1000000n,"guard");
require(c<=1000000n,"guard");
require(d<=1000000n,"guard");
if (op===0n){
require(y>0n,"guard");
require(b===0n,"guard");
require(d===0n,"guard");
cell.a=y;
cell.b=x;
}
else if (op===1n){
require(b>0n,"guard");
require(y>a,"guard");
require(d===0n,"guard");
cell.c=y;
cell.d=x;
}
else if (op===2n){
require(y>=a,"guard");
require(b>x,"guard");
cell.b=b-x;
}
else if (op===3n){
require(y>=a,"guard");
require(b===x,"guard");
cell.a=c;
cell.b=d;
cell.c=0n;
cell.d=0n;
}
else {
require(d===x,"guard");
require(c===y,"guard");
cell.c=0n;
cell.d=0n;
}
}
