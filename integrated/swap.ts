import {type Mut,type Signer,type Pubkey,type TokenAccount,type TokenProgram,type u64,require,findProgramAddressBump,requirePda,programId} from "typesol";
/** @discriminator 0x2b00000000000000 */
export interface State { authority:Pubkey; value:u64; custody:Pubkey; recipient:Pubkey; }
/** @discriminator 0x0100000000000000 */
export function trade(a:Signer,s:Mut<State>,c:Mut<TokenAccount>,e:Mut<TokenAccount>,d:Mut<TokenAccount>,f:Mut<TokenAccount>,spl:TokenProgram,n:u64,minimum:u64):void {
  const bump=findProgramAddressBump(["vault",a.key],programId());
  requirePda(s,["vault",a.key],bump);
  require(s.authority===a.key && s.custody===c.key && s.recipient===d.key,"keys");
  require(c.owner===s.key && d.owner===s.key && e.owner===a.key && f.owner===a.key,"owner");
  require(c.mint===e.mint && d.mint===f.mint && c.mint!==d.mint,"mint");
  require(!c.isFrozen && !e.isFrozen && !d.isFrozen && !f.isFrozen,"frozen");
  const x=c.amount;
  const y=d.amount;
  const v=s.value;
  require(n>0n && n<=1000000n,"range");
  require(v>0n && v<=1000000n,"range");
  require(x>0n && x<=1000000n,"range");
  require(y>0n && y<=1000000n,"range");
  const q=y*(n*997n)/(x*1000n+n*997n);
  require(q>0n && q>=minimum && q<=y && f.amount+q>=q,"quote");
  s.value=v+n*3n/1000n;
  spl.transfer(e,c,a,n);
  spl.transfer(d,f,s,q,["vault",a.key,bump]);
}
