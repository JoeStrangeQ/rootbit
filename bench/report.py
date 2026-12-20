"""Check matched measurements and generate a Markdown summary."""
import csv
from pathlib import Path
from statistics import median

base = Path(__file__).resolve().parent
names = {"rootbit":"Rootbit 1.0 RC","assembly":"Handwritten sBPF","c":"Optimized C","quasar":"Quasar","typesol":"TypeSOL","v061":"Rootbit 0.6.1", "v05":"Rootbit 0.5", "anchor":"Anchor", "pinocchio":"Pinocchio", "rust":"Optimized Rust", "lean":"Lean-SVM"}
paths = {("counter",1):"Increment", ("vault",1):"Deposit", ("vault",2):"Withdraw",
         ("escrow",1):"Fund", ("escrow",2):"Release"}
cu, sizes, bumps = {}, {}, {}
seeds = [9,10,11]
with (base/"results.csv").open() as f:
    for row in csv.DictReader(f):
        impl, prog = row["implementation"], row["program"]
        tag, seed, bump, size, units = (int(row[x]) for x in ("tag","seed","bump","elf_bytes","compute_units"))
        key = impl, prog, tag, seed
        assert key not in cu and impl in names and (prog,tag) in paths and seed in seeds
        assert bumps.setdefault((prog,seed),bump) == bump
        assert sizes.setdefault((impl,prog),size) == size
        assert size == (base/"bin"/impl/(prog+".so")).stat().st_size
        cu[key] = units
assert len(cu)==165
out = ["# Rootbit 1.0 RC integration benchmarks", "",
       "Nine implementations and two historical baselines ran 51 checks on each of three authorities in LiteSVM 0.18.1. Across all 33 executables, 165 successful transactions and 1,518 rejection cases passed.", "",
       "## Compute units per transaction", "",
       "The first table shows the median of the three authorities for each operation. Lower values mean less compute. Each column is independent. A row may combine different authorities.", ""]
def table(cols, rows):
    out.append("| Implementation | " + " | ".join(cols) + " |")
    out.append("|---|"+"---:|"*len(cols))
    best = list(map(min,zip(*rows)))
    for name, row in zip(names.values(), rows):
        cells=[f"**{v:,}**" if v==lo else f"{v:,}" for v,lo in zip(row,best)]
        out.append(f"| {name} | "+" | ".join(cells)+" |")
    out.append("")
table(paths.values(),[[median(cu[i,p,t,k] for k in seeds) for p,t in paths] for i in names])
out.extend(["## Complete ELF size in bytes",""])
progs=["counter","vault","escrow"]
table(progs, [[sizes[i,p] for p in progs] for i in names])
import json
profiles = json.loads((base/"profiles.json").read_text())
instructions = {}
for sample in profiles:
    key = sample['implementation'], sample['program'], sample['tag'], sample['seed']
    assert cu[key] == sample['total_cu'] and key not in instructions
    instructions[key] = sample['instructions']
assert len(instructions)==30
out.extend(["## Atomic DeFi transactions", "",
    "Each transaction starts from a vault balance of 100. Two instructions withdraw 17 and fund escrow. The third releases all 17 to the designated vendor. Each instruction makes a real SPL Token CPI. A separate invalid release verifies rollback of both transfers and both program states. Columns show median transaction CU across three authorities.", "",
    "| Implementation | Withdraw and fund | Withdraw, fund and release |","|---|---:|---:|"])
atomic={}
for row in csv.DictReader((base/"atomic.csv").open()):
    i,k,n=row["implementation"],int(row["seed"]),int(row["legs"])
    assert (i,k,n) not in atomic and int(row["vault_bump"])==bumps["vault",k] and int(row["escrow_bump"])==bumps["escrow",k]
    atomic[i,k,n]=int(row["cu"])
assert len(atomic)==60
for i,name in names.items():
    if i=="v05":continue
    out.append("| "+name+" | "+" | ".join(str(median(atomic[i,k,n] for k in seeds)) for n in (2,3))+" |")
out.extend(["","[Atomic transaction data](atomic.csv) · [Source execution profiles](profiles.json)","",
    "## Matched transactions", "", "Authorities require different numbers of PDA attempts. Rootbit, assembly and C compute canonical PDAs with SHA-256 and runtime curve validation in descending bump order. The other implementations use their own PDA paths. The extra [low-bump fixture](fallback.csv) exercises eight search attempts. These are fixed cases, not an estimate of mainnet frequency.", ""])
for seed in seeds:
    out.extend([f"### Authority seed {seed}", "", "PDA bumps were " + ", ".join(f"{p} {bumps[p,seed]}" for p in progs)+".", ""])
    table(paths.values(), [[cu[i,p,t,seed] for p,t in paths] for i in names])
stress={}
for r in csv.DictReader((base/"fallback.csv").open()):
    assert r["seed"]=="16" and r["bump"]=="248" and r["program"]=="vault"
    key=r["implementation"],int(r["tag"])
    assert key not in stress
    stress[key]=int(r["compute_units"])
assert len(stress)==20
out.extend(["## Low-bump vault stress case", "", "Seed 16 was selected specifically to exercise the bounded retry loop. These measurements are excluded from the three-authority medians. The compiler uses two inline attempts and continues the same search at bump 253.", "", "| Implementation | Deposit | Withdraw |","|---|---:|---:|"])
for i,name in names.items():
    if i!="v05":out.append(f"| {name} | {stress[i,1]} | {stress[i,2]} |")
out.append("")
out.extend(["## Scope", "", "The tests start with existing accounts. Escrow release requires the depositor to sign and sends the full amount to the preselected token account. The Anchor variant uses Anchor account constraints with manual dispatch and the Solana SDK for token calls. The optimized Rust variant uses unsafe raw offsets. None of the implementations is audited.", "", "[Raw measurements](results.csv) · [Methods and build instructions](REPRODUCE.md) · [Shared specification](SPEC.md)"])
(base/"REPORT.md").write_text("\n".join(out)+"\n")
