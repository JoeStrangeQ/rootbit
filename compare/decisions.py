"""Generate matched cases using the pinned upstream study's Python oracle."""
from random import Random
from pathlib import Path
import sys
sys.path.insert(0, str(Path(sys.argv[1]) / "vectors"))
from oracle import oracle

r = Random(240010)
pick = r.randint
def draw(op):
    n = lambda: pick(1, 1000000)
    if op == 1:
        return [pick(10000000, 100000000), n()*100, pick(1,10000), n()*10, n()*10]
    if op == 2:
        return [n(), 1000000, n(), n()*1000]
    if op in (3,4):
        return [n(), n(), n(), n(), n(), pick(500000,890000000), pick(0,10000)]
    if op == 5:
        return [n(), n(), n(), n(), n(), pick(0,1000)]
    if op == 6:
        return [n(), n(), n(), 1000000, pick(0,1000), pick(0,1000)]
    if op == 7:
        return [pick(10000000,1000000000), pick(10000000,1000000000)]
    if op == 8:
        return [pick(0,1),pick(500000,890000000),pick(0,1000),pick(0,1000),
                pick(0,100000),n(),n(),n(),n()]
    if op == 9:
        return [n(),pick(0,1000),n(),n(),n(),n()]
    return [n()*4,n(),n(),n(),n()*4,n(),n(),n()]

for op in range(1,11):
    seen = set()
    while len(seen) < 10000:
        args = [op, *draw(op)]
        args += [0]*(10-len(args))
        result = oracle(args)
        if result[0] and tuple(args) not in seen:
            seen.add(tuple(args))
            print(len(seen)-1, *args, *result, sep=",")
