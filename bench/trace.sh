#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -B - <<'PY'
import json
from pathlib import Path
from profile_cu import profile
data = [record for seed in (9,10,11) for impl in ("v05","rootbit")
        for record in profile(seed,impl,None)]
Path("bench/profiles.json").write_text(json.dumps(data,indent=2)+"\n")
PY
python3 -B bench/report.py
