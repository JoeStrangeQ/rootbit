"""Reference programs for permissionless transactions against preconfigured pools."""
from pathlib import Path
header="""input amount:u64 limit:u64
account user signer
account pool mut owned kind:u64 inbound:pubkey outbound:pubkey oracle:pubkey provider:pubkey principal:u64 debt:u64 last:u64 paused:u64
account pay mut token
account receive mut token
account inbound mut token
account outbound mut token
account feed price:u64 confidence:u64 updated:u64 active:u64
account time clockvar
callee spl "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
pda pool = ["market", inbound.key, outbound.key]
require pool.paused == 0
require amount > 0
require pool.inbound == inbound.key
require pool.outbound == outbound.key
require inbound.authority == pool.key
require outbound.authority == pool.key
require pay.authority == user.key
require receive.authority == user.key
require pay.mint == inbound.mint
require receive.mint == outbound.mint
require pay.mint != receive.mint
"""
legs="""require payout > 0
require payout >= limit
require inbound.balance + amount >= amount
require receive.balance + payout >= payout
invoke(spl, [write(pay),write(inbound),sign(user)], [u8(3),u64(amount)])
invoke(spl, [write(outbound),write(receive),sign(pool)], [u8(3),u64(payout)])
accept
"""
programs={
'swap':'''require pool.kind == 1
require inbound.balance > 0
require outbound.balance > 0
let adjusted = amount * 9970
let payout = (outbound.balance * adjusted) / (inbound.balance * 10000 + adjusted)
''',
'liquidate':'''require pool.kind == 2
require pool.oracle == feed.key
require pool.provider == feed.owner
require feed.active == 1
require feed.price > 0
require feed.updated <= time.slot
require time.slot - feed.updated <= 20
require feed.confidence * 100 <= feed.price
let low = feed.price - feed.confidence
let high = feed.price + feed.confidence
require pool.debt * 4000000 > pool.principal * high * 3
require amount == pool.debt
let payout = (amount * 1050000) / high
require payout <= pool.principal
pool.debt = 0
pool.principal = pool.principal - payout
''',
'fill':'''require pool.kind == 3
require pool.debt > 0
require amount % pool.debt == 0
let payout = amount / pool.debt
require payout <= pool.principal
pool.principal = pool.principal - payout
''',
'stake':'''require pool.kind == 4
require pool.principal > 0
require inbound.balance > 0
let payout = (amount * pool.principal) / inbound.balance
pool.principal = pool.principal + payout
'''}
for k,v in programs.items():
    Path(k+'.root').write_text('program '+k+'\n'+header+v+legs)

# Pyth Receiver PriceUpdateV2 with Full verification. The extra byte is
# allocated to accommodate the larger Partial enum variant.
import hashlib
disc=int.from_bytes(hashlib.sha256(b'account:PriceUpdateV2').digest()[:8],'little')
layout='account feed disc:u64 writer:pubkey level:u8 id:pubkey price:u64 confidence:u64 e0:u8 e1:u8 e2:u8 e3:u8 updated:u64 previous:u64 ema:u64 ema_conf:u64 posted:u64 pad:u8'
ph=header.replace('account feed price:u64 confidence:u64 updated:u64 active:u64',layout)
checks=f"""require pool.oracle == feed.id
require pool.provider == feed.owner
require feed.disc == {disc}
require feed.level == 1
require feed.e0 == 250
require feed.e1 == 255
require feed.e2 == 255
require feed.e3 == 255
require feed.price > 0
require feed.price <= 9223372036854775807
require feed.updated > 0
require feed.updated <= time.unix_timestamp
require time.unix_timestamp - feed.updated <= 20
"""
v=programs['liquidate']
Path('pyth.root').write_text('program pyth\n'+ph+v[:v.index('require pool.oracle')]+checks+v[v.index('require feed.confidence'):]+legs)

# USD per SOL with eight decimal places and equal token units.
sol=Path('pyth.root').read_text().replace('program pyth','program sol_usd').replace('feed.e0 == 250','feed.e0 == 248').replace('4000000','400000000').replace('1050000','105000000')
Path('sol_usd.root').write_text(sol)
