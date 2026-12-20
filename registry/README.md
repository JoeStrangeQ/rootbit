# Static Rootbit package registry

The package manager ships with fixed, markets and layouts at 0.9.0. These modules contain checked fixed-point helpers, a swap quote and reward helpers, and reusable layouts.

~~~sh
rootbit packages
rootbit new example
cd example
rootbit install markets@0.9.0
rootbit deps
~~~

Add use markets after the program header to call quote30, rewards or proceeds. Commit the lockfile and vendor directory. The compiler reads pinned local content without accessing the network.

To prepare a read-only public mirror, review modules under rb/stdlib, run python3 registry/build.py, and serve only registry/public over HTTPS. The [catalog](public/index.json) maps exact versions to SHA-256 digests. Files are named by their content digest. The builder rejects changes to existing releases. Retain older published files when adding versions. Upload requires maintainer review and control of the deployment destination.

Point rootbit packages --registry at a local directory or HTTPS root. For remote installs, supply both --registry URL and --sha256 DIGEST after the exact package name. Verify that digest through a trusted independent channel. HTTP and redirects are refused. The catalog itself is unsigned. No public host is configured or contacted by default.
