<p align="center"><img src="site/logo.png" width="108" alt="Rootbit logo"></p>
<h1 align="center">Rootbit</h1>
<p align="center"><strong>Write it. Prove it. Run it.</strong></p>
<p align="center">A verification-first programming language for Solana</p>
<p align="center"><a href="CHANGELOG.md">v2.2.0</a> · <a href="LANGUAGE.md">Language</a> · <a href="V15.md">Developer tools</a> · <a href="verified/README.md">Verification</a> · <a href="https://srmessisol.github.io/rootbit/">Benchmark dashboard</a></p>

Rootbit compiles account declarations, checked arithmetic, program-derived addresses (PDAs) and cross-program invocations (CPIs) directly to Solana sBPF. You can inspect the binary IR, read the emitted assembly and check supported state transitions with Z3.

> [!WARNING]
> Rootbit is experimental and unaudited. Use trusted source and disposable test accounts. See [security boundaries](SECURITY.md) and the [review packet](REVIEW.md).

## First program

From the repository root, use a Python 3.10+ virtual environment. The verification extra installs Z3.

~~~sh
python3 -m pip install '.[verify]'
rootbit template counter demo
rootbit test demo/src/main.root examples/counter_cases.json
rootbit build demo/src/main.root --emit asm
~~~

The [counter](rb/templates/counter.root) requires a positive increment and a writable, program-owned account that signed the transaction. The test suite covers success, zero input, missing authorization and overflow.

~~~text
program counter
input amount:u64
account state signer mut owned value:u64
require amount > 0
state.value = state.value + amount
accept
~~~

## Verify a transfer

The [transfer example](verified/transfer.root) requires the sum of the two balances to remain unchanged on successful execution.

~~~text
invariant source.balance + destination.balance == old(source.balance) + old(destination.balance)
~~~

~~~sh
rootbit verify verified/transfer.root --equivalence
~~~

Inspect the report for assumptions, instruction ranges and hashes before and after late optimization. The verifier checks supported instruction patterns and symbolic state transitions. It assumes correct runtime syscalls. Read [what the proofs cover](verified/README.md) before relying on them.

## Build and inspect

| Task | Command |
|---|---|
| Compile a swap to ELF | `rootbit build integrated/swap.root` |
| Generate a TypeScript client | `rootbit build integrated/swap.root --emit ts` |
| Generate a Rust client | `rootbit build integrated/swap.root --emit rs` |
| Step through local test cases | `rootbit debug demo/src/main.root examples/counter_cases.json` |
| Open the local playground | `rootbit play` |

See [binary architecture](BINARY.md), [editor support](editor/README.md) and the [developer guide](V15.md). The standalone C++ backend supports a subset of the language.

## Compute benchmarks

The [2.2 study](compare/README.md) replays 1,000 paired inputs per operation across ten implementations. The default compiler preserves diagnostics. The optional `--compact-errors` build merges internal error codes and shares return paths.

| 32 operations | Mean CU | P95 | Max | Mean ELF |
|---|---:|---:|---:|---:|
| Rootbit 2.2 default | 44.898 | 48 | 48 | 736 B |
| Rootbit 2.2 compact | 45.492 | 48 | 49 | 599 B |
| Handwritten sBPF | 46.739 | 49 | 50 | 603 B |

The [14-operation comparison](compare/REPORT.md#14-financial-and-validator-calculations) uses 1,000 accepted inputs per operation across ten programs. Rootbit averaged **240.59 CU** against **828.63 CU** for Rattle, leading on mean CU in all 14. Rootbit led all nine rivals on each operation by mean CU. Its 10,208-byte financial ELF was the smallest, ahead of handwritten sBPF (11,288) and Rattle (18,104). See the [port generation and layout differences](compare/README.md#reading-the-ten-way-comparison). The [signed DeFi study](integrated/STRESS.md) remains a separate historical experiment.

[Open the Playground](https://srmessisol.github.io/rootbit/playground.html) to compile, profile and download an ELF in your browser. Supported examples run in a local LiteSVM worker. Measured CU appear separately from estimated instruction counts. The dashboard reports LiteSVM measurements.

[TypeScript and IDL](sdk/README.md) · [Verification boundaries](verified/README.md#linked-arithmetic-in-21) · [Public CI](https://github.com/SrMessiSOL/rootbit/actions/workflows/benchmarks.yml)

### Integrated settlement (1.5)

The [randomized LiteSVM study](integrated/random/REPORT.md) measured nine implementations on 1,000 inputs per action. Each successful settlement checks a PDA and makes two direct token calls. Lower mean compute units (CU) are better.

| Implementation | Swap | Stake | Repay | Fill | Mean CU |
|---|---:|---:|---:|---:|---:|
| Rootbit 1.5 | 3,107.14 | 3,115.04 | 3,123.51 | 3,133.97 | **3,119.91** |
| Handwritten sBPF | 3,112.14 | 3,122.04 | 3,129.51 | 3,138.97 | 3,125.66 |

The 5.75 CU difference applies to the tested binaries and preinitialized states. Independent reproduction is pending. The [fixed suite](integrated/REPORT.md) uses a different input distribution.

[Interactive dashboard](https://srmessisol.github.io/rootbit/) · [Method and reproduction](integrated/README.md) · [Input fixtures](integrated/random/cases.csv) · [Raw measurements](integrated/random/results.csv)

## Development

~~~sh
python3 tools/bootstrap.py
python3 -m unittest discover -s tests
bash verified/reproduce.sh
~~~

For the full local checks, run `bash tools/check.sh` with the benchmark toolchains installed.

[Contributing](CONTRIBUTING.md) · [Release history](CHANGELOG.md) · [MIT license](LICENSE) · [Third-party notices](notices)
