# Contributing

Use a clean checkout with Git, Python 3.12 and Node 22 to reproduce the pull request checks. In a virtual environment run

~~~sh
python3 -m pip install z3-solver==4.13.4.0
bash tools/regressions.sh
~~~

This generates the ignored binary fixtures locally and runs all Python tests under `tests/`, then checks the binaries against `tests/fixtures.sha256`. For intentional code generation changes, review the affected binaries and update their fixture hashes separately. The refresh tool leaves these baselines alone. Name new test modules `test_*.py`. Pull requests run with read-only repository permissions and do not run the optional multi-compiler replay.

Stage new source and test files with `git add` so the manifest includes them. Then regenerate the compiler bundle and checksums from the tracked working tree, including unstaged edits. Review the diff before committing.

~~~sh
python3 tools/refresh.py
python3 tools/refresh.py --check
git add docs/compiler.zip SHA256SUMS
~~~

The check builds the bundle in a temporary directory and leaves tracked files untouched. For changes to packaging, the editor or DeFi examples also run

~~~sh
python3 tools/package.py
node --check editor/extension.js
bash defi/features.sh
~~~

Include one positive and one rejecting fixture for new syntax. For optimizer changes supply an unoptimized comparison, invalid inputs, CU measurements and ELF sizes. If executable hashes change, regenerate affected measurements before updating the report. Avoid changes that remove safety checks to improve CU scores. See [security guidance](SECURITY.md) before reporting vulnerabilities. Contributions to the original Rootbit code use the repository MIT license.
