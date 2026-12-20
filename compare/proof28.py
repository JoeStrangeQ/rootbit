"""Validate unchanged dispatch arms and mathematical cut rules for the paired path."""
import json
import z3 as z
from pathlib import Path
from verify_finance import Compiler, Program, ir
from rb import branches, helperproof, refinement


def paired_rules():
    # Real relaxation with unit gaps for unsigned integer operands.
    B=1<<21
    M=1<<64
    a,d,x,h,l,q,r,u,v,w,t=z.Reals('a d x h l q r u v w t')
    proved=[]
    def rule(name, pre, *goals):
        s=z.Solver()
        s.set(timeout=15000)
        s.add(*pre,z.Not(z.And(*goals)))
        if s.check()!=z.unsat:
            raise ValueError(name)
        proved.append(name)
    bounds=[d>=1,d<B*B,a==h*B+l,a<=d,l>=0,h>=0,l<=B-1,h<=B-1,
            x>=0,x<=M-1,q>=0,r>=0,r<=d,x==q*d+r]
    rule('split products',bounds,h*r<M//2,l*r<M//2,q*a<=x)
    # r=d is allowed for the second share when y=0.
    digits=[*bounds,u>=0,v>=0,v<=d-1,h*r==u*d+v,w>=0,t>=0,t<=d-1,
            v*B+l*r==w*d+t]
    result=q*a+u*B+w
    rule('carry bounds',digits,v*B+l*r<M)
    rule('single rounding',digits,result*d+t==a*x)
    rule('quotient fits',[*bounds,result*d+t==a*x,t>=0],result<=x)
    k=z.Real('scale')
    rule('normalization',[d>=1,a>=0,a<=d,k>=1,k*d<=M-1,x>=0,x<=M-1],
         a*k<M,a*k*x<k*d*M)
    return proved


if __name__=='__main__':
    blob=ir.encode(Path('compare/full.root').read_text())
    p=Program(blob)
    c=Compiler(p)
    c.paired=c.live_alloc=c.compact_errors=True
    binary=c.build()[0]
    targets={c.labels[k]:k for k in ('power','ratio')}
    helpers=helperproof.prove(binary,c.labels['ratio'],c.labels['power'])
    rules=paired_rules()
    arms=[]
    for op in range(1,15):
        if op==2:
            continue
        result=branches.validate(p,binary,operation=op,targets=targets,intervals=(op==13))
        if result['status']!='proved' or result['elf_sha256']!=helpers['elf_sha256']:
            raise ValueError('incomplete proof')
        del result['solver_queries']
        arms.append(result)
    print(json.dumps(dict(arms=arms,helpers=helpers,arithmetic=refinement.arithmetic(),
        claim_arithmetic=rules,scope='Claim has arithmetic lemmas and differential tests only. No IR to ELF equivalence claim for operation 2.'),indent=2,sort_keys=True))
