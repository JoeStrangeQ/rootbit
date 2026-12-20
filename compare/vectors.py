"""Generate identical bounded inputs for all ten programs."""
import ast
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "suite"))
from workloads import GROUPS

rng = random.Random(250032)
for group, rows in GROUPS.items():
    for op, (name, expr) in enumerate(rows):
        # Evaluate only the repository's fixed, unsigned arithmetic expressions.
        tree = ast.parse(expr, mode="eval")
        for node in ast.walk(tree):
            if isinstance(node, ast.Div):
                node.__class__ = ast.FloorDiv
        code = compile(tree, "<workload>", "eval")
        for case in range(10000):
            env = dict(x=rng.randint(1, 10000), y=rng.randint(1, 10000),
                       z=rng.randint(1, 10000), v=rng.randint(0, 10000))
            expected = eval(code, {"__builtins__": {}}, env)
            print(group, name, op, case, *env.values(), expected, sep=",")
