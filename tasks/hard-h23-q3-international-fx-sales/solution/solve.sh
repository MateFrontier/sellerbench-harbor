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
expected = set(["orders_uk", "merchandise_sales_uk_usd", "taxes_and_duties_uk_usd", "orders_au", "merchandise_sales_au_usd", "taxes_and_duties_au_usd", "orders_ca", "merchandise_sales_ca_usd", "taxes_and_duties_ca_usd", "orders_row", "merchandise_sales_row_usd", "taxes_and_duties_row_usd"])
if isinstance(raw, dict) and "answer" in raw and isinstance(raw["answer"], dict) and expected <= set(raw["answer"].keys()):
    ans = raw["answer"]
else:
    ans = raw
pathlib.Path("/app/answer.json").write_text(json.dumps(ans, indent=2) + "\n")
PY
