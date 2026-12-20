set -eu
cd "$(dirname "$0")"
python3 make.py
for p in *.root;do python3 ../rootbit.py "$p";done
