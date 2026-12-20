# Local LiteSVM worker

Use stable Rust with the wasm32-unknown-unknown target, clang with wasm support and wasm-bindgen-cli 0.2.130. Run `bash playground/build.sh` from the repository root, then `python3 tools/playground.py` and serve docs over HTTP.

Each measurement creates a fresh LiteSVM 0.18.1 instance. The worker runs the compiled ELF with synthetic accounts and signature verification disabled. Only successful fixed data fixtures without PDAs or CPI are supported. No keys, RPC or funds are needed. The rent fixture (operation 11, input 0) consumes 72 CU on both native and browser builds.

The Apache-2.0 Solana svm-measure 4.3.2 sources in vm/measure use web-time for elapsed wall time on wasm. The changes replace Instant in measure.rs and macros.rs and add the dependency and re-export. Compute metering is unchanged. Other dependencies are pinned in vm/Cargo.lock.
