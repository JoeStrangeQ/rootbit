# Contributing

Use Python 3.10+ and a clean checkout. Run the following checks after changing the compiler.

~~~sh
python3 tools/bootstrap.py
python3 -m unittest discover -s tests
python3 tools/package.py
node --check editor/extension.js
bash defi/features.sh
~~~

Include one positive and one rejecting fixture for new syntax. For optimizer changes supply an unoptimized comparison, invalid inputs, CU measurements and ELF sizes. If executable hashes change, regenerate affected measurements before updating the report. Avoid changes that remove safety checks to improve CU scores. See [security guidance](SECURITY.md) before reporting vulnerabilities. Contributions to the original Rootbit code use the repository MIT license.
