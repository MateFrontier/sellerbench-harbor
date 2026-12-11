#!/bin/bash
set -euo pipefail
mkdir -p /logs/verifier
python3 /tests/verify.py --answer /app/answer.json --key /tests/answer_key.json --out-dir /logs/verifier
