"""Uniform full-width draws mixed with upstream application distributions."""
import random
import sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1])/'vectors'))
from generate import candidate, row
from oracle import oracle, U64, U24, MIN_RAISE, HARD_MAX, FEE_MIN, FEE_MAX

joint = sys.argv[2:3] == ["--joint"]
if joint and (len(sys.argv)!=4 or not sys.argv[3].isdecimal() or not 0<=int(sys.argv[3])<2**64):
    raise SystemExit("--joint needs one unsigned 64-bit seed")
v34 = joint or sys.argv[2:] == ["--v34"]
v33 = v34 or sys.argv[2:] == ["--v33"]
precision = v33 or sys.argv[2:] == ["--v32"]
tuned = precision or sys.argv[2:] == ["--v31"]
global_alloc = tuned or sys.argv[2:] == ["--v30"]
adaptive = global_alloc or sys.argv[2:] == ["--v29"]
fresh = adaptive or sys.argv[2:] == ["--v28"]
holdout = sys.argv[2:] == ["--holdout"]
extended = fresh or not sys.argv[2:] or holdout or sys.argv[2:] == ["--development"]
if sys.argv[2:] and not extended: raise SystemExit("expected --development, --holdout, --v28, --v29, --v30, --v31 or --v32")
rng=random.Random(180010)
pick=rng.randint
def wide(op):
    n=lambda: rng.getrandbits(64)
    if op==1:return row(op,pick(MIN_RAISE,U64),n(),pick(1,10000),n(),n())
    if op==2:
        raised=pick(1,U64)
        return row(op,pick(0,raised),raised,pick(0,raised),n())
    if op in (3,4):
        return row(op,n(),n(),n(),n(),n(),pick(FEE_MIN,FEE_MAX),pick(0,10000))
    if op==5:return row(op,n(),n(),n(),n(),n(),n())
    if op==6:return row(op,n(),n(),n(),n(),n(),n())
    if op==7:return row(op,pick(MIN_RAISE,U64),pick(MIN_RAISE,HARD_MAX))
    if op==8:
        mode=pick(0,2)
        cliff=pick(FEE_MIN,FEE_MAX)
        periods=pick(0,65535)
        reduction=pick(0,cliff//max(1,periods) if mode==1 else 10000)
        return row(op,mode,cliff,periods,n(),reduction,n(),n(),pick(0,U24),pick(0,U24))
    if op==9:return row(op,n(),n(),n(),n(),n(),n())
    if op==11:return row(op,n(),pick(0,10485760),n(),pick(0,10485760),rng.getrandbits(32),pick(1,2))
    if op==12:return row(op,pick(0,1),rng.getrandbits(32),rng.getrandbits(32),1024*pick(32,256),n(),pick(1,65535))
    if op==13:return row(op,pick(1,12),*(pick(0,16320) for _ in range(3)),pick(0,64),n(),pick(0,1400000),pick(0,67108864),n())
    if op==14:return row(op,pick(0,50000000),pick(0,50000000),pick(0,20000000),rng.getrandbits(32),rng.getrandbits(32))
    return row(op,*(n() for _ in range(8)))

for op in ([8] if holdout else range(1,15)):
    seen=set()
    for batch in range(10 if extended else 1):
        if extended:
            rng.seed(((int(sys.argv[3]) << 12) if joint else 590000 if v34 else 550000 if v33 else 510000 if precision else 470000 if tuned else 430000 if global_alloc else 390000 if adaptive else 350000 if fresh else 240000 if holdout else 230000 if sys.argv[2:] else 310000) + 100*op + batch)
        while len(seen)<1000*(batch+1):
            args=wide(op) if len(seen)%2 else candidate(op,rng)
            out=oracle(args)
            if out[0] and args not in seen:
                print(len(seen),*args,*out,sep=',')
                seen.add(args)
