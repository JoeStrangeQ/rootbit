# 1.5.0 release checklist

This checklist covers the Rootbit language, compiler and developer tools.

## Release contents

The source archive excludes compiled ELFs, generated TypeSOL C, distribution artifacts and local build directories. Run tools/bootstrap.py to recreate Rootbit fixtures. The separate local replay archive includes compiled comparisons. Keep that archive private until all third-party redistribution terms are confirmed. The MIT license covers original Rootbit work. The notices directory records selected external licenses. Cargo lockfiles, toolchain references and benchmark instructions identify additional dependencies.

## Before publishing

1. Confirm contributor rights, the Rootbit name, MIT choice and copyright attribution. Verify dependency notices. Keep externally compiled comparison binaries out of the source repository.
2. Choose a repository owner, maintainer contacts, security reporting channel, package namespace and VS Code publisher identity. The VSIX uses a local placeholder publisher. Enable private vulnerability reporting and review CI permissions.
3. Build in a clean environment, inspect the source archive and run CI on the intended hosting service. Test the extension interactively in VS Code. Check benchmark outputs against the recorded hashes and verify the nine toolchain builds independently.
4. Request an independent security review. Document the scope and known limitations prominently. Treat the package as experimental. Require a separate security and governance review before any real custody or deployment.
5. Tag the approved commit and sign checksums with a maintainer-controlled key. Publish only the approved artifacts.

## Status of 1.5.0

The full Linux distribution embeds CPython. Independent C++ compiler parity, full Token-2022 instruction coverage, hosted publication, independent reproduction and third-party audit are outstanding. Budget checks depend on the declared external cost. The historical reports retain their original version names. The integrated report uses the 1.5 verified builds and retained comparison binaries.

## Version 1.5 staging

The static site build is local. Serve the site directory over HTTP for the browser worker. It includes an experimental source archive, documentation, example proofs, benchmark data and an in-browser compiler. Keep the replay archive private. Review distribution rights, the Pyodide dependency, package names and publisher identity before publishing. Complete [external review](REVIEW.md) before making any independent assurance claim.

From the repository root after bootstrapping, run bash verified/reproduce.sh, python3 tools/archive.py and python3 site/build.py to build the site in dist/site. The site's source checksum covers the linked public source ZIP. Keep dist/site separate from the rest of dist. The static files have no credentials or deployment configuration.

For 1.5 see [the developer commands](V15.md). The prepublication staging ZIP contains only the static site and the public source ZIP. Do not upload the entire dist folder. Keep benchmark replay files separate. No claim of an external audit or independent benchmark validation is authorized by this build.
