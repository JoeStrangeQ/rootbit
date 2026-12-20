"""Render separate finance and signed comparisons, avoiding cross-suite rankings."""
import json
import sys
from pathlib import Path

NAMES = dict(rootbit="Rootbit", assembly="sBPF assembly", c="Optimized C",
             rust="Optimized Rust", lean="Lean-SVM", pinocchio="Pinocchio",
             anchor="Anchor", typesol="TypeSOL", quasar="Quasar", rattle="Rattle", sated="Sated")
OPS = dict(enumerate(["Wallet allowance","Receipt claim","Input-fee swap",
    "Output-fee swap","Add liquidity","Remove liquidity","Pump purchase",
    "Fee schedule","Vesting","Vault coverage","Rent transition","Compute budget",
    "Leader priority","Block admission"],1))
OPS = {str(k):v for k,v in OPS.items()}
OPS.update(swap="Swap",stake="Stake",repay="Loan repayment",fill="Order fill",
           liquidate="Liquidation")


def render(data, final=False):
    overall=data['aggregate']
    print(f"Rootbit placed first on {overall['wins']:,} of {overall['cases']:,} paired inputs. "
          f"It tied for first on {overall['ties']:,} and trailed on {overall['losses']:,}.\n")
    print('| Implementation | Mean CU | P95 | Maximum |')
    print('|---|---:|---:|---:|')
    for name,v in sorted(overall['metrics'].items(),key=lambda pair:pair[1]['mean']):
        print(f"| {NAMES[name]} | {v['mean']:,.3f} | {v['p95']:,} | {v['maximum']:,} |")
    print('\n| Operation | Rootbit mean | Best rival | Rival mean | Wins | Ties | Losses |')
    print('|---|---:|---|---:|---:|---:|---:|')
    for op,entry in data['operations'].items():
        stats=entry['metrics']
        ours=stats['rootbit']['mean']
        if len(stats)==1:
            print(f'| {OPS[op]} | {ours:,.3f} | Unpaired | — | — | — | — |')
            continue
        best=min((k for k in stats if k!='rootbit'),key=lambda k:stats[k]['mean'])
        print(f"| {OPS[op]} | {ours:,.3f} | {NAMES[best]} | {stats[best]['mean']:,.3f} | "
              f"{entry['wins']:,} | {entry['ties']:,} | {entry['losses']:,} |")
    print(f"\nInput SHA-256 `{data['inputs_sha256']}`", end="\n" if final else "\n\n")


if __name__=='__main__':
    print('# Extended replay · v2.6\n')
    print('Each operation has 10,000 inputs. Lower CU is better. See [reproduction steps](EXTENDED.md).\n')
    print('## Finance and validator calculations\n')
    render(json.loads(Path(sys.argv[1]).read_text()))
    if len(sys.argv)>3:
        print("## v2.3 development sample · short power versus disabled\n")
        trial=json.loads(Path(sys.argv[3]).read_text())
        changes=trial["changes"]
        print("Compared with short power disabled, {:,} cases got cheaper, {:,} got more expensive and {:,} stayed the same.\n".format(changes["faster"], changes["slower"], changes["unchanged"]))
        render(trial)
    if len(sys.argv)>4:
        print("## v2.3 Fee schedule · unseen inputs with short power\n")
        render(json.loads(Path(sys.argv[4]).read_text()))
    print('## Signed DeFi transactions\n')
    print('Liquidation is shown separately and excluded from the paired aggregate.\n')
    render(json.loads(Path(sys.argv[2]).read_text()),final=True)
