# SellerBench v1 × Harbor (`sellerbench-harbor`)

Native [Harbor](https://github.com/harbor-framework/harbor) (`schema_version = "1.4"`) integration for **SellerBench v1**, shipped with a curated **18-task Frontier-Failure Sample Pack** (`tasks/`) where frontier models (`Claude Opus 5.5`, `GPT-6.2 Astra`, `Gemini 4 Neon`, `Grok 4.20`) fail (`0%` solve rate across 10 of the 14 real tasks), plus a universal converter (`scripts/convert_to_harbor.py`) for all 500 `dev` and 150 `preview` synthetic tasks.

See [**`FAILURE_SHOWCASE.md`**](FAILURE_SHOWCASE.md) for the side-by-side table of **Ground Truth vs what Claude Opus 5.5, GPT-6.2 Astra, and Gemini 4 Neon actually submitted** on every task.

---

## 1. What Is in `tasks/` (18 Flagship Hard Environments)

- **`hard-h06` … `hard-h26` (6 Real Hardened Store Tasks):** Real store exports where platform status flags and reality diverge (`0/12` solved across all 4 frontier labs on `h06`, `h17`, `h19`, `h23`).
- **`routine-r08` … `routine-r106` (6 `0%`-Solve Real Routine Store Tasks):** Randomly drawn ordinary real stores across month-end close (`R1`), shipping speed (`R3`), customer cohorts (`R4`), refunds (`R5`), and cash collections (`R7`) where **all four frontier labs scored `0%`**.
- **`marketing-m1-10` & `marketing-m3-01` (2 Real Marketing Tasks):** Real Customer.io lifecycle email (`M1`, human vs machine opens) and abandonment offer targeting (`M3`) tasks where frontier models stumbled.
- **`synth-d1003` … `synth-d1041` (4 Multi-Table Calibrated Synthetic Tasks):** Public-safe multi-mechanism stores covering flash-sale product reviews, bank payout vs card-processor `balance_transactions.csv` reconciliation, quarterly chargeback/dispute fees, and 17-field customer support ticket queues.

Every task directory follows Harbor `schema_version = "1.4"`:
```text
tasks/<task-name>/
├── task.toml                 # Harbor v1.4 metadata, resource limits, no-network verifier policy
├── instruction.md            # Neutral operator prompt + file manifest -> writes /app/answer.json
├── environment/
│   ├── Dockerfile            # python:3.12-slim + pandas, numpy, duckdb (no keys or tests inside!)
│   └── data/                 # De-identified relational CSVs + README.md data dictionary
├── tests/                    # Uploaded by Harbor ONLY after agent finishes (network_mode = "no-network")
│   ├── test.sh               # Runs verify.py -> writes /logs/verifier/reward.json + grade_detail.json
│   ├── verify.py             # Exact SellerBench grader (reward, field_score, material_money_error)
│   └── answer_key.json       # Typed ground truth, tolerances, and adjudicated joint readings
└── solution/
    ├── solve.sh              # Reference oracle solution (scores 1.0 on all 18/18 tasks)
    └── solve.py              # Executable Python ledger derivation from /app/data/*.csv
```

### Multi-Metric RL Rewards (`/logs/verifier/reward.json`)
Every Harbor trial emits both strict and shaped numeric rewards natively into Harbor's `VerifierResult.rewards`:
- `reward`: `1.0` iff **every** requested field passes within SellerBench tolerances (`±$0.01` money, `±0.01` pp percent, exact counts), else `0.0`.
- `field_score`: `0.0`–`1.0` share of fields right (dense shaped reward for RL / GRPO).
- `fields_right`, `fields_total`, and `material_money_error` (`1` if any money field misses by `>1%` and `>$1.00`, else `0`).

---

## 2. Running with Harbor (`harbor` v0.28+ pre-installed in `.venv`)

```bash
cd /Users/rory/documents_/work/MateLabs/sellerbench-harbor

# 1. Validate Harbor v1.4 schemas, privacy audit, and all 18 oracle derivations (no Docker required)
.venv/bin/pytest -v

# 2. Run the Harbor reference oracle across all 18 tasks (requires Docker Desktop running)
.venv/bin/harbor run -p tasks --agent oracle --n-concurrent 4

# 3. Evaluate Claude Code, Codex, Gemini CLI, OpenHands, or Terminus-2 locally via Docker
export ANTHROPIC_API_KEY=...
.venv/bin/harbor run -p tasks --agent claude-code --model anthropic/claude-opus-5-5 --n-concurrent 4

# 4. Scale out to 100+ parallel cloud sandboxes (Daytona / Modal / E2B / GKE)
export DAYTONA_API_KEY=...
.venv/bin/harbor run -p tasks --agent claude-code --model anthropic/claude-opus-5-5 --env daytona --n-concurrent 64

# 5. Run a single hard task by glob filter
.venv/bin/harbor run -p tasks -i "*r36*" --agent codex --model openai/gpt-6.2-astra
```

---

## 3. Converting All 500 Public `dev` or 150 `preview` Tasks to Harbor

```bash
# Convert all 500 synthetic dev tasks into Harbor environments
.venv/bin/python scripts/convert_to_harbor.py --split dev --out tasks_dev500

# Rebuild the 18 flagship hard tasks + FAILURE_SHOWCASE.md + PRIVACY_AUDIT.json
.venv/bin/python scripts/convert_to_harbor.py --preset hard18 --out tasks
```
