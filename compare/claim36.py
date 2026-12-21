"""Independent integer oracle and deterministic Claim pilot vectors."""
from itertools import product
from pathlib import Path

MAX = 2**64 - 1


def claim(a, b, c, d):
    if any(type(x) is not int or not 0 <= x <= MAX for x in (a, b, c, d)):
        raise ValueError("malformed u64")
    if b == 0 or a > b or c > b:
        return None
    return 1, a*d//b, a*(b-c)//b, 0, 0, 0


def vectors(directory):
    edges = (0, 1, 2, 3, 2**21, 2**42-1, 2**42, 2**42+1, 2**63, MAX-1, MAX)
    counts = [0, 0]
    with (directory/'full.csv').open('x') as good, (directory/'bad.csv').open('x') as bad:
        for args in product(edges, repeat=4):
            result = claim(*args)
            lane = int(result is None)
            # Nonzero padding catches accidental dependencies on unused fields.
            print(counts[lane], 2, *args, MAX, 1, MAX, 2, MAX, *(result or ()),
                  file=bad if lane else good, sep=',')
            counts[lane] += 1
    return counts


if __name__ == '__main__':
    import sys
    print(vectors(Path(sys.argv[1])))
