import {type Mut,type Signer,type Pubkey,type TokenAccount,type TokenProgram,type u64,require,findProgramAddressBump,requirePda,programId} from "typesol";
/** @discriminator 0x2c00000000000000 */
export interface State { authority:Pubkey; value:u64; custody:Pubkey; recipient:Pubkey; }
/** @discriminator 0x0100000000000000 */
export function run1(a:Signer,s:Mut<State>,c:Mut<TokenAccount>,e:Mut<TokenAccount>,spl:TokenProgram,n:u64):void {
  require(n>0n && s.authority===a.key,"authority");
  const bump=findProgramAddressBump(["escrow",a.key],programId());
  requirePda(s,["escrow",a.key],bump);
  require(s.custody===c.key && c.owner===s.key && c.mint===e.mint && !c.isFrozen && !e.isFrozen,"custody");
  require(e.owner===a.key,"external");
  require(s.value===0n,"fund"); s.value=n;
  spl.transfer(e,c,a,n);
}
/** @discriminator 0x0200000000000000 */
export function run2(a:Signer,s:Mut<State>,c:Mut<TokenAccount>,e:Mut<TokenAccount>,spl:TokenProgram,n:u64):void {
  require(n>0n && s.authority===a.key,"authority");
  const bump=findProgramAddressBump(["escrow",a.key],programId());
  requirePda(s,["escrow",a.key],bump);
  require(s.custody===c.key && c.owner===s.key && c.mint===e.mint && !c.isFrozen && !e.isFrozen,"custody");
  require(s.recipient===e.key,"external");
  require(s.value===n,"release"); s.value=0n;
  spl.transfer(c,e,s,n,["escrow",a.key,bump]);
}
