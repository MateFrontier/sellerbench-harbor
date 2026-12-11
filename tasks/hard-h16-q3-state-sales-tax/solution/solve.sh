#!/bin/bash
set -euo pipefail
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
ln -s /app/data "$WORK/pack"
mkdir -p "$WORK/key"
cp /solution/solve.py "$WORK/key/solve.py"
cd "$WORK"
RAW=$(python3 "$WORK/key/solve.py")
RAW_JSON="$RAW" python3 - <<'PY'
import json, os, pathlib
raw = json.loads(os.environ["RAW_JSON"])
expected = set(["sales_tax_ny", "sales_tax_nc", "sales_tax_nj", "sales_tax_il", "sales_tax_ga", "sales_tax_fl", "sales_tax_ma", "sales_tax_va", "sales_tax_oh", "sales_tax_ne", "sales_tax_ct", "sales_tax_nv", "sales_tax_other_states", "sales_tax_total"])
if isinstance(raw, dict) and "answer" in raw and isinstance(raw["answer"], dict) and expected <= set(raw["answer"].keys()):
    ans = raw["answer"]
else:
    ans = raw
pathlib.Path("/app/answer.json").write_text(json.dumps(ans, indent=2) + "\n")
PY
