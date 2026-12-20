# Rootbit 1.5 review packet

This is an experimental development release. The checks below were developed and run locally by the implementer. Independent reproduction and external compiler and security review remain open. No auditor has endorsed these results.

## Review boundaries

* The verifier trusts parsing and IR decoding, supported Solana syscall specifications, the solver and its own instruction models. Review rb/entry.py against the loader ABI and rb/equiv.py against the target instruction semantics. Review the transition from entry to the symbolic body and the compiler-supplied section map.
* The entry grammar recognizes a limited set of linked instruction forms. The PDA path supports one short literal plus one account key. Check the stack slots, seed lifetimes, descending candidate order, failure exits and fallback. The model assumes a correct runtime and does not implement cryptographic primitives.
* Compare the wire layouts for all five token cases with their successful token-program effects. Check the treatment of withheld fees, token access permissions, signer descriptors and token authority. Hooks, arbitrary extensions, callbacks and external protocol semantics are outside this model.
* The program proofs cover a subset of straight-line programs. The verifier compares success or rejection and selected state, not exact error numbers, resource exhaustion, economics or all possible programs. Check whether unsupported constructs fail closed. Review counterexamples for reachability in the real runtime.
* Review package provenance, editor integration, the localhost server, browser worker and dependency notices separately. The static playground downloads Pyodide. Use example source only.

## Reproduction

Record the source digest, commit, host, compiler, solver, Rust and Solana toolchain versions. Run the following in a clean virtual environment.

~~~sh
python3 -m pip install '.[verify]'
python3 tools/bootstrap.py
python3 -m unittest discover -s tests
bash verified/reproduce.sh
python3 integrated/random_report.py
~~~

Rebuild all nine implementations using [the benchmark instructions](integrated/README.md). Compare hashes and rerun the fixed and randomized trials. Record any differences in toolchains or binary digests. Include extra seeds selected before running the comparison. Review the negative fixtures and signed transaction logs. Disclose all deviations and disagreements.

## External sign-off

Record reviewer identity and independence, commit and artifact hashes, scope, findings, remediation, retest results and remaining assumptions. Establish a private reporting channel before publishing. The local replay package includes external binaries and is excluded from the public kit. The release has no token, mint address, private keys, wallet connections or deployment instructions.
