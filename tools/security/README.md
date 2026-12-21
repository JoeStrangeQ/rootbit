# Reviewing outside submissions

Use trusted copies of these tools on Linux. Never run the versions supplied in a PR. Treat instructions, archives, build tools and tests as untrusted. Do not approve Actions or move a patch onto an internal branch to run CI. Before any merge recheck all signatures, the exact head, parent diffs, mode changes, manifests and generated files. Keep contributor credit and implement from a behavioral specification on a clean baseline.

Run from an audited clone with a trusted Git configuration. Resolve BASE and HEAD to full commit IDs. Inspect each parent separately, including merges. A successful scan means the reader finished, not that the change is safe.

    private=$(mktemp -d)
    bash tools/security/local-review . "$BASE" "$HEAD" > "$private/report"
    bash tools/security/review-vm "$VM_ROOT" d401a747a9232758337240c75bffca460b549a60 < "$private/report"

Use a private temporary directory for the data file. Proceed only after a zero exit status. The VM takes the escaped report as opaque bytes, checks its digest and runs only independent baseline probes. No external script is evaluated. For a new trusted revision review and change the allowlist and probes together.

The tested host uses Ubuntu 22.04 x86-64, user namespaces, cpio, static BusyBox and system Python 3.10. VM_ROOT is a private directory populated by extracting trusted Ubuntu debs with dpkg-deb -x after verifying ubuntu.lock with sha256sum -c from the download directory. Keep this runtime outside the repository. QEMU runs via TCG with no NIC, shared directories, disks, monitor or credentials. The host kernel, libraries, firmware, Git, QEMU and system Python remain trusted. Recheck security updates before reusing historical package pins. This is not a facility for arbitrary code execution.

# CI and release trust

Actions are pinned by commit. Verify updates against upstream. Regressions use a Linux x86-64 Z3 wheel hash. Verification checks TypeScript and the Lean reference archive before extraction. Hosted runner images and setup-managed runtimes remain platform dependencies. The full multi-toolchain replay is quarantined outside Actions pending complete toolchain pinning. Its legacy scripts still download external code. Never run them on a credentialed workstation.

For a reviewed clean checkout, run bash tools/security/reproduce.sh NEW_DIRECTORY. The release workflow builds compiler.zip and full.so twice for v* tags on main history. Only the comparison job gets attestation rights. It runs no repository code. Require the successful workflow before distributing artifacts. Protect tags and limit creation to maintainers. Verify downloaded files against the intended tag and trusted workflow with a current GitHub CLI.

    gh attestation verify compiler.zip --repo SrMessiSOL/rootbit --signer-workflow SrMessiSOL/rootbit/.github/workflows/provenance.yml --source-ref "refs/tags/$TAG"
    gh attestation verify full.so --repo SrMessiSOL/rootbit --signer-workflow SrMessiSOL/rootbit/.github/workflows/provenance.yml --source-ref "refs/tags/$TAG"

An attestation binds artifacts to a workflow and source. It does not establish correctness or protect an already compromised source tree.
