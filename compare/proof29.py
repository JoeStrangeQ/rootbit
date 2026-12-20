"""Certify Receipt Claim in the linked adaptive binary."""
import json
import struct
from pathlib import Path
from verify_finance import Compiler, Program, ir
from proof28 import paired_rules
from rb import branches, helperproof, refinement
from rb.pairproof import certify


if __name__=='__main__':
    blob=ir.encode(Path('compare/full.root').read_text())
    p=Program(blob)
    c=Compiler(p)
    c.adaptive=c.paired=c.live_alloc=c.compact_errors=True
    binary=c.build()[0]
    targets={c.labels[k]:k for k in ('power','ratio')}
    helpers=helperproof.prove(binary,c.labels['ratio'],c.labels['power'])
    targets['pair']=certify(list(struct.iter_unpack('<BBhi',binary[120:])))
    rules=paired_rules()
    result=branches.validate(p,binary,operation=2,targets=targets)
    if result['status']!='proved' or result['elf_sha256']!=helpers['elf_sha256']:
        raise ValueError('incomplete proof')
    del result['solver_queries']
    print(json.dumps(dict(arms=[result],helpers=helpers,arithmetic=refinement.arithmetic(),
        claim_arithmetic=rules,scope='Single owned account ABI, fixed selector 2, paired cut rules and local call semantics.'),indent=2,sort_keys=True))
