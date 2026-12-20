"""Profile Rootbit source against LiteSVM executions without adding instructions."""
import argparse
import csv
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
from collections import Counter
from rb.compiler import Compiler
from rb.ir import encode
from rb.language import Program

ROOT = Path(__file__).resolve().parent
BENCH = ROOT / "bench"


def with_sections(elf):
    # solana-sbpf 0.23's tracing loader requires an ELF section-name table.
    # Append non-loadable metadata only. The executable segment stays identical.
    buf = bytearray(elf)
    names = b"\0.shstrtab\0.text\0"
    buf.extend(names)
    buf.extend(bytes(-len(buf) % 8))
    struct.pack_into("<Q", buf, 40, len(buf))
    struct.pack_into("<HHH", buf, 58, 64, 3, 1)
    buf.extend(bytes(64))
    buf.extend(struct.pack("<IIQQQQIIQQ", 1, 3, 0, 0, len(elf), len(names), 0, 0, 1, 0))
    buf.extend(struct.pack("<IIQQQQIIQQ", 11, 1, 6, 1<<32, 120, len(elf)-120, 0, 0, 8, 0))
    assert buf[120:len(elf)] == elf[120:]
    return buf


def profile(seed, impl, name):
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        compilers = {}
        for n in ([name] if name else ["counter","vault","escrow"]):
            compiler = Compiler(Program(encode((ROOT/"examples"/f"{n}.root").read_text())), impl=="rootbit")
            elf, _ = compiler.build()
            if elf != (BENCH/"bin"/impl/f"{n}.so").read_bytes():
                raise ValueError("source and binary disagree, rebuild " + n)
            (folder / f"{n}.so").write_bytes(with_sections(elf))
            compilers[n] = compiler
        env = dict(os.environ, ROOTBIT_PROFILE=temp, SBF_TRACE_DIR=str(folder/"active"))
        env.pop("SBF_TRACE_FILTER", None)
        args = ["cargo","+stable","run","--quiet","--locked","--manifest-path",
                str(BENCH/"harness/Cargo.toml"),"--",impl,str(seed)]
        if name:
            args.append(name)
        out = subprocess.check_output(args, text=True, env=env)
        for row in csv.DictReader(out.splitlines()):
            n = row["program"]
            compiler = compilers[n]
            path = folder / f"{n}-{row['tag']}"
            pid, cost = (path/"metadata").read_text().split()
            regs, = [f.with_suffix(".regs") for f in path.glob("*.program_id") if f.read_text()==pid]
            counts = Counter(pc for pc, in struct.iter_unpack("<88xQ",regs.read_bytes()))
            blocks = []
            for (label, start), end in zip(compiler.sections, [x[1] for x in compiler.sections[1:]] + [len(compiler.insns)]):
                visits = sum(counts[i] for i in range(start,end))
                if visits:
                    blocks.append(dict(section=label, instructions=visits))
            total = int(row["compute_units"])
            executed = sum(counts.values())
            assert executed == sum(b["instructions"] for b in blocks)
            yield dict(program=n, tag=int(row["tag"]), seed=seed, implementation=impl,
                       total_cu=total, token_cu=int(cost), instructions=executed,
                       stack_bytes=compiler.peak, sections=blocks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", nargs="?", choices=["counter","vault","escrow"])
    parser.add_argument("--seed", type=int, default=9)
    parser.add_argument("--no-opt", action="store_true")
    args = parser.parse_args()
    print(json.dumps(list(profile(args.seed, "v05" if args.no_opt else "rootbit", args.program)), indent=2))
