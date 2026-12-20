"""Validate paired measurements and regenerate the public tables."""
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "suite"))
from workloads import GROUPS

names = dict(rootbit="Rootbit 2.6", assembly="Handwritten sBPF", c="Optimized C",
             rust="Optimized Rust", lean="Lean-SVM", pinocchio="Pinocchio",
             anchor="Anchor", typesol="TypeSOL", quasar="Quasar", rattle="Rattle", sated="Sated")
decisions = ["Wallet allowance", "Receipt claim", "Input-fee swap", "Output-fee swap",
             "Add liquidity", "Remove liquidity", "Pump purchase", "Fee schedule",
             "Vesting", "Vault coverage"]
micro = [(g, op) for g, ops in GROUPS.items() for op, _ in ops]
kernels = [("kernels",str(i)) for i in range(1,11)]
wide = [("full", str(i)) for i in range(1,15)]
native = [n for n in names if n!="sated"]
pairs = ["rootbit","rattle"]
entries = {(g,op,k):{} for g,op in micro+kernels+wide
           for k in (names if g=="full" else pairs if g=="kernels" else [*native,"matched","detailed"])}
sizes = {}
with gzip.open(here/"results.csv.gz","rt") as f:
    reader = csv.reader(f)
    next(reader)
    for k,g,op,case,cu,size in reader:
        v = entries[g,op,k]
        if int(case) in v or int(cu)<=0 or int(size)<=0 or sizes.setdefault((g,k),int(size))!=int(size):
            raise ValueError((g,op,k,case))
        v[int(case)] = int(cu)
for key, data in entries.items():
    if data.keys()!=set(range(10000)):
        raise ValueError(key)

def summary(ops, impls):
    rows = {}
    for k in impls:
        a = sorted(x for g,o in ops for x in entries[g,o,k].values())
        rows[k] = dict(mean=mean(a), median=median(a), p95=a[len(a)*95//100-1],
                       maximum=a[-1], bytes=mean(sizes[g,k] for g,o in ops))
    return rows

def section(ops, impls, labels):
    result = {"All operations":summary(ops,impls)}
    for item,label in zip(ops,labels):
        result[label] = summary([item],impls)
    return result

data = dict(names=names, micro=section(micro,native,[o for g,o in micro]),
            signed=section(micro,["matched","rattle"],[o for g,o in micro]),
            decisions=section(kernels,pairs,decisions), full=section(wide,names,decisions+["Rent transition","Compute budget","Leader priority","Block admission"]))
data["detailed"] = section(micro,["detailed",*native[1:]],[o for g,o in micro])
for t in data["detailed"].values():
    t["rootbit"]=t.pop("detailed")
(here.parent/"docs"/"comparison.js").write_text("const study="+json.dumps(data,separators=(',',':'))+";\n")
lines = ["# Rootbit 2.6 · LiteSVM results","","[Method, domains and caveats](README.md) · [Raw measurements](results.csv.gz)",
         "", "10,000 paired successes per operation. Lower is better. ELF bytes are averaged over modules.",""]
for key,title in [('micro','32 operations, compact errors'),('detailed','32 operations, default error codes'),('signed','32 operations, signed state and u64 tag'),('decisions','10 bounded decisions, common layout'),('full','14 financial and validator calculations')]:
    table = data[key]
    rows = table["All operations"]
    lines += ["## "+title,"","| Implementation | Mean CU | Median | P95 | Max | ELF bytes |",
              "|---|---:|---:|---:|---:|---:|"]
    for k,r in sorted(rows.items(),key=lambda x:x[1]["mean"]):
        name = names.get(k,"Rootbit 2.6 (signed)")
        lines.append(f'| {name} | {r["mean"]:.3f} | {r["median"]} | {r["p95"]} | {r["maximum"]} | {r["bytes"]:,} |')
    rb = "matched" if key=="signed" else "rootbit"
    wins = sum(t[rb]["mean"]<t["rattle"]["mean"] for o,t in table.items() if o!="All operations")
    lines += ["",f'Rootbit used fewer mean CU than Rattle in {wins} of {len(table)-1} operations.',"",
              "| Operation | Rootbit mean CU | Rattle mean CU |","|---|---:|---:|"]
    for o,t in table.items():
        lines.append(f'| {o} | {t[rb]["mean"]:.3f} | {t["rattle"]["mean"]:.3f} |')
    if key in ("micro","detailed","full"):
        deltas=[t["assembly"]["mean"]-t["rootbit"]["mean"] for op,t in table.items() if op!="All operations"]
        lines += ["",f'Against handwritten sBPF by mean CU, Rootbit won {sum(x>0 for x in deltas)}, tied {deltas.count(0)} and lost {sum(x<0 for x in deltas)}.',"",
                  "| Operation | Rootbit mean CU | Handwritten mean CU |","|---|---:|---:|"]
        for op,t in table.items():
            lines.append(f'| {op} | {t["rootbit"]["mean"]:.3f} | {t["assembly"]["mean"]:.3f} |')
    lines.append("")
(here/"REPORT.md").write_text("\n".join(lines))
