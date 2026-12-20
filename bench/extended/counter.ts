import {type Mut,type Signer,type Pubkey,type TokenAccount,type TokenProgram,type u64,require,findProgramAddressBump,requirePda,programId} from "typesol";
/** @discriminator 0x2a00000000000000 */
export interface State { authority:Pubkey; value:u64; }
/** @discriminator 0x0100000000000000 */
export function run1(a:Signer,s:Mut<State>,n:u64):void {
  require(n>0n && s.authority===a.key,"authority");
  const bump=findProgramAddressBump(["counter",a.key],programId());
  requirePda(s,["counter",a.key],bump);
  s.value=s.value+n;
}
