"""Produce unique rejected boundary mutations without changing the operation tag."""
import csv
import random
from pathlib import Path
import sys


def generate(path, oracle, kernels, seed):
    rng = random.Random(seed)
    seen = {op: set() for op in kernels}
    edges = (0, 1, 2**32, 2**63, 2**64 - 1)
    with open(path) as f:
        for fields in csv.reader(f):
            values = list(map(int, fields[1:11]))
            op = values[0]
            assert tuple(map(int, fields[11:])) == oracle(values) and int(fields[11]) == 1
            count = kernels[op][1]
            for attempt in range(500):
                mutated = values.copy()
                for j in rng.sample(range(1, count+1), min(1+attempt//5, count)):
                    mutated[j] = rng.choice(edges) if rng.randrange(4) else rng.getrandbits(64)
                key = tuple(mutated)
                if key not in seen[op] and not oracle(key)[0]:
                    print(len(seen[op]), *key, sep=',')
                    seen[op].add(key)
                    break
            else:
                raise ValueError(f'no rejection for {op}')
    if len(seen)!=14 or any(len(rows)!=10000 for rows in seen.values()):
        raise ValueError('incomplete input corpus')


if __name__ == '__main__':
    sys.path.insert(0, str(Path(sys.argv[1])/'vectors'))
    from oracle import oracle, KERNELS
    generate(sys.argv[2], oracle, KERNELS, int(sys.argv[3]))
