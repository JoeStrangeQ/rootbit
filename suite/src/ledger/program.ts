import {type Mut, type u64, require} from "typesol";
/** @discriminator 0x2a00000000000000 */
export interface Cell { value: u64; }
/** @discriminator 0x01 */
export function run(cell: Mut<Cell>, op:u64, x:u64, y:u64, z:u64):void {
    const v = cell.value;
    require(op<4n && x>0n && x<=10000n && y>0n && y<=10000n && z>0n && z<=10000n && v<=10000n,"domain");
    if (op === 0n) { cell.value = (v + x); }
    else if (op === 1n) { cell.value = ((v >= x) ? (v - x) : 0n); }
    else if (op === 2n) { cell.value = (v + ((v * y) / 10000n)); }
    else { cell.value = (v ^ ((v ^ x) & y)); }
}
