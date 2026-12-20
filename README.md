<p align="center"><img src="site/logo.png" width="108" alt="Rootbit logo"></p>
<h1 align="center">Rootbit</h1>
<p align="center"><strong>Write it. Prove it. Run it.</strong></p>
<p align="center">A verification-first programming language for Solana</p>
<p align="center"><a href="CHANGELOG.md">v2.4.0</a> · <a href="LANGUAGE.md">Language</a> · <a href="V15.md">Developer tools</a> · <a href="verified/README.md">Verification</a> · <a href="https://srmessisol.github.io/rootbit/">Benchmark dashboard</a></p>

Rootbit compiles account declarations, checked arithmetic, program-derived addresses (PDAs) and cross-program invocations (CPIs) directly to Solana sBPF. You can inspect the binary IR, read the emitted assembly and check supported state transitions with Z3.

Try **Checked portfolio** in the [playground](https://srmessisol.github.io/rootbit/playground.html). Step through a checked array write and inspect the registers, then change the index to 4 to trigger the bounds check. See the [language guide](LANGUAGE.md#checked-data-and-functions-in-24).

```sh
python3 rootbit.py test examples/v24/portfolio.root examples/v24/portfolio.json
bash compare/differential.sh
```

The differential test needs the [benchmark toolchain and Cargo cache](compare/README.md). It checks one portfolio fixture against a reference model with and without optimizations.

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

[Enter the community benchmark challenge](CHALLENGE.md) · [Interactive dashboard](https://srmessisol.github.io/rootbit/#full)

**Community result** · [Sated by TheTradoor](compare/SATED.md) wins Vault Coverage 54 CU to 68. Including this additional entry, Rootbit leads 13 of 14 financial operations and 130,000 of 140,000 cases.

The [2.4 study](compare/README.md) replays 10,000 paired inputs per operation across ten implementations. The default compiler preserves diagnostics. The optional `--compact-errors` build merges internal error codes and shares return paths.

| 32 operations | Mean CU | P95 | Max | Mean ELF |
|---|---:|---:|---:|---:|
| Rootbit 2.4 default | 44.899 | 48 | 48 | 736 B |
| Rootbit 2.4 compact | 45.492 | 48 | 49 | 599 B |
| Handwritten sBPF | 46.739 | 49 | 50 | 603 B |

The [14-operation comparison](compare/REPORT.md#14-financial-and-validator-calculations) uses 10,000 accepted inputs per operation across ten implementations. Rootbit averaged **238.05 CU** against **833.92 CU** for Rattle. The 10,216-byte financial ELF was smallest. See [signed DeFi measurements](integrated/STRESS.md) for the separate nine-way study and [challenge rules](CHALLENGE.md) to contribute a faster port.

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
