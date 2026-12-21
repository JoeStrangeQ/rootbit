# Contributing

Use a clean checkout with Git, Python 3.12 and Node 22 to reproduce the pull request checks. In a virtual environment run

~~~sh
python3 -m pip install z3-solver==4.13.4.0
bash tools/regressions.sh
~~~

This generates the ignored binary fixtures locally and runs all Python tests under `tests/`, then checks the binaries against `tests/fixtures.sha256`. For intentional code generation changes, review the affected binaries and update their fixture hashes separately. The refresh tool leaves these baselines alone. Name new test modules `test_*.py`. The regression workflow runs with read-only repository permissions and do not run the optional multi-compiler replay.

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

## Pull requests targeting main

These rules apply to everyone, including maintainers. Open your PR early if you need feedback. Before merging, check the following.

1. **Sign every incoming commit.** [Set up commit signing](https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits), use `git commit -S` and check that GitHub marks each commit **Verified**. A sign-off with `-s` alone is insufficient. To sign your latest unpublished change, use `git commit --amend --no-edit -S`. Coordinate before rewriting any shared branch.
2. **Get a Greptile confidence score of 5/5 on the latest commit.** If a review is missing, ask a maintainer to comment `@greptile please review this PR.` Address findings and request a fresh review after pushing changes, including rebases and re-signing. A completed review alone does not satisfy the score requirement.
3. **Check the results.** Open the PR's Checks tab and inspect **Rootbit / Greptile 5/5**. The [workflow](.github/workflows/greptile.yml) checks GitHub signatures and reads the Greptile bot's summary for the exact head SHA. Missing, stale or unrecognized evidence blocks merging. If the check appears stale, link the bot summary and head SHA in the PR so a maintainer can rerun the workflow.

Keep regression tests green, resolve conflicts and address maintainer feedback. A passing automated check does not replace technical review.
