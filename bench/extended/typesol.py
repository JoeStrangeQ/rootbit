from pathlib import Path
for i,g in enumerate(['counter','vault','escrow']):
    src='''import {type Mut,type Signer,type Pubkey,type TokenAccount,type TokenProgram,type u64,require,findProgramAddressBump,requirePda,programId} from "typesol";
'''
    src+=f'/** @discriminator 0x{42+i:02x}00000000000000 */\nexport interface State {{ authority:Pubkey; value:u64;'
    if i:src+=' custody:Pubkey; recipient:Pubkey;'
    src+=' }\n'
    for tag in range(1,2+bool(i)):
        src+=f'/** @discriminator 0x{tag:02x}00000000000000 */\nexport function run{tag}(a:Signer,s:Mut<State>,'
        if i:src+='c:Mut<TokenAccount>,e:Mut<TokenAccount>,spl:TokenProgram,'
        src+='n:u64):void {\n'
        src+=f'''  require(n>0n && s.authority===a.key,"authority");
  const bump=findProgramAddressBump(["{g}",a.key],programId());
  requirePda(s,["{g}",a.key],bump);
'''
        if i:
            src+='  require(s.custody===c.key && c.owner===s.key && c.mint===e.mint && !c.isFrozen && !e.isFrozen,"custody");\n'
            src+='  require('+('s.recipient===e.key' if i==2 and tag==2 else 'e.owner===a.key')+',"external");\n'
        if i==2:
            src+=('  require(s.value===0n,"fund"); s.value=n;\n' if tag==1 else '  require(s.value===n,"release"); s.value=0n;\n')
        else:src+='  s.value=s.value'+('+' if tag==1 else '-')+'n;\n'
        if i:src+=('  spl.transfer(e,c,a,n);\n' if tag==1 else f'  spl.transfer(c,e,s,n,["{g}",a.key,bump]);\n')
        src+='}\n'
    Path(g+'.ts').write_text(src)
