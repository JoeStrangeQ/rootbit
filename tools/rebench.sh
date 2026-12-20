set -eu
cd "$(dirname "$0")/.."
python3 tools/bootstrap.py
cd defi
bash run.sh > results.tmp
test "$(wc -l < results.tmp)" -eq 406
mv results.tmp results.csv
sha256sum bin/*/*.so > SHA256SUMS
python3 report.py >REPORT.md
