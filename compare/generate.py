"""Emit the eight Rattle modules from the common workload definitions."""
import ast
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "suite"))
from workloads import GROUPS

def render(expr):
    tree = ast.parse(expr, mode="eval").body
    if isinstance(tree, ast.IfExp):
        return "if %s { %s } else { %s }" % tuple(
            ast.unparse(n) for n in (tree.test, tree.body, tree.orelse))
    return expr

for name, rows in GROUPS.items():
    body = """pub fn run(args: [u64; 5], state: [u64; 2]) -> [u64; 2] {
    let op = args[1];
    let x = args[2];
    let y = args[3];
    let z = args[4];
    let v = state[1];
    if state[0] != 42 || args[0] != 1 || op >= 4 || v > 10000 { return [0; 2]; }
    if x == 0 || y == 0 || z == 0 { return [0; 2]; }
    if x > 10000 || y > 10000 || z > 10000 { return [0; 2]; }
"""
    for i, (_, expr) in enumerate(rows):
        result = render(expr)
        if i < 3:
            body += f"    if op == {i} {{ return [42, {result}]; }}\n"
        else:
            body += f"    [42, {result}]\n}}\n"
    (here / "rattle" / (name + ".rt")).write_text(body)
