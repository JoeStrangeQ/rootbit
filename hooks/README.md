# Resolve Token-2022 transfer hook accounts offline

This Rust helper resolves Execute extra account metas using the pinned SPL transfer hook and TLV account resolution libraries. The caller supplies trusted local snapshots. It never submits a transaction or reads a signing key.

~~~sh
cargo +stable run --locked --manifest-path hooks/Cargo.toml -- PROGRAM SOURCE MINT DESTINATION AUTHORITY AMOUNT SNAPSHOT_DIR
~~~

Use base58 public keys and a raw token amount. Place the raw bytes of the validation PDA and any accounts referenced by account-data seeds in the snapshot directory, named by public key. Verify the mint's hook program, validation account owner and snapshot provenance before use. The helper derives the validation address and resolves fixed addresses, PDA seeds and indexed accounts supported by the pinned SDK. It emits each public key and access mode followed by the hook program and validation address. Review write privileges. Supply those accounts in order to the client and corresponding Rootbit transfer arguments. Unsupported signer or duplicate extra accounts fail closed.

This is client tooling for the pinned interface. It does not automatically inject dynamic accounts into compiled programs. Run cargo +stable test --locked --manifest-path hooks/Cargo.toml for the mint and amount seed fixture.
