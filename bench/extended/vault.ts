import {type Mut,type Signer,type Pubkey,type TokenAccount,type TokenProgram,type u64,require,findProgramAddressBump,requirePda,programId} from "typesol";
/** @discriminator 0x2b00000000000000 */
export interface State { authority:Pubkey; value:u64; custody:Pubkey; recipient:Pubkey; }
/** @discriminator 0x0100000000000000 */
export function run1(a:Signer,s:Mut<State>,c:Mut<TokenAccount>,e:Mut<TokenAccount>,spl:TokenProgram,n:u64):void {
  require(n>0n && s.authority===a.key,"authority");
  const bump=findProgramAddressBump(["vault",a.key],programId());
  requirePda(s,["vault",a.key],bump);
  require(s.custody===c.key && c.owner===s.key && c.mint===e.mint && !c.isFrozen && !e.isFrozen,"custody");
  require(e.owner===a.key,"external");
  s.value=s.value+n;
  spl.transfer(e,c,a,n);
}
/** @discriminator 0x0200000000000000 */
export function run2(a:Signer,s:Mut<State>,c:Mut<TokenAccount>,e:Mut<TokenAccount>,spl:TokenProgram,n:u64):void {
  require(n>0n && s.authority===a.key,"authority");
  const bump=findProgramAddressBump(["vault",a.key],programId());
  requirePda(s,["vault",a.key],bump);
  require(s.custody===c.key && c.owner===s.key && c.mint===e.mint && !c.isFrozen && !e.isFrozen,"custody");
  require(e.owner===a.key,"external");
  s.value=s.value-n;
  spl.transfer(c,e,s,n,["vault",a.key,bump]);
}
