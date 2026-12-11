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
expected = set(["ornaments_units", "ornaments_value", "fire_starters_units", "fire_starters_value", "garden_statues_units", "garden_statues_value", "candles_units", "candles_value", "flowers_bulbs_units", "flowers_bulbs_value", "total_units", "total_value"])
if isinstance(raw, dict) and "answer" in raw and isinstance(raw["answer"], dict) and expected <= set(raw["answer"].keys()):
    ans = raw["answer"]
else:
    ans = raw
pathlib.Path("/app/answer.json").write_text(json.dumps(ans, indent=2) + "\n")
PY
