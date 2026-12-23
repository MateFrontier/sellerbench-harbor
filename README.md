<p align="center">
  <img src="figures/sellerbench_banner.jpg" width="100%" alt="SellerBench v1 — What drives a sale in the $7 trillion ecommerce market?">
</p>

<h1 align="center">SellerBench v1 × Harbor</h1>

<p align="center">
  <b>Hard Real-Store & Multi-Table Commerce Environments for Frontier Agent Evaluation & RL</b><br>
  Rory Garton-Smith, Harry Dixon, Cody George, Elliot Rampono, Fletcher Ehlers, Sofia DeMay, Ashley Volpert, Brod Rampono, Josh Bode, Paul Lanyon<br>
  <i>Mate Labs · Checkmate Intelligence Inc.</i>
</p>

<p align="center">
  <a href="https://labs.usemate.ai/sellerbench"><img src="https://img.shields.io/badge/Leaderboard-labs.usemate.ai-05070b?style=for-the-badge&labelColor=05070b&color=2e94d6" alt="Leaderboard"></a>
  <a href="https://github.com/MateFrontier/sellerbench/blob/main/paper/SellerBench_v1.pdf"><img src="https://img.shields.io/badge/Paper-SellerBench_v1.pdf-05070b?style=for-the-badge&labelColor=05070b&color=f47230" alt="Paper PDF"></a>
  <a href="https://github.com/harbor-framework/harbor"><img src="https://img.shields.io/badge/Framework-Harbor_v1.4-05070b?style=for-the-badge&labelColor=05070b&color=105864" alt="Harbor v1.4"></a>
  <a href="FAILURE_SHOWCASE.md"><img src="https://img.shields.io/badge/Showcase-18_Hard_Failures-05070b?style=for-the-badge&labelColor=05070b&color=f3bf9f" alt="18 Hard Failures"></a>
</p>

---

**`sellerbench-harbor`** packages **SellerBench v1** natively for [**Harbor**](https://github.com/harbor-framework/harbor) (`schema_version = "1.4"`), featuring a curated **18-environment Frontier-Failure Pack (`tasks/`)** focused on the exact real-store accounting, fulfillment, tax, and marketing tasks where frontier agents (**Claude Opus 5.5**, **GPT-6.2 Astra**, **Gemini 4 Neon**, and **Grok 4.20**) fail (`0%` solve rate across 10 of the 14 real tasks), alongside a one-command converter (`scripts/convert_to_harbor.py`) for all 500 synthetic `dev` and 150 `preview` tasks.

> **Want to see exactly what every frontier model got wrong?** Open [**`FAILURE_SHOWCASE.md`**](FAILURE_SHOWCASE.md) for the field-by-field comparison of **Ground Truth vs Claude Opus 5.5 vs GPT-6.2 Astra vs Gemini 4 Neon** across all 18 environments.

---

## Why Frontier Agents Ace Synthetic Stores and Stumble on Real Ones

<p align="center">
  <img src="figures/anatomy_of_a_task.png" width="100%" alt="Anatomy of a SellerBench task: The Pack, The Question, The Sandbox, and The Grader">
</p>

Each environment gives the agent one store's complete relational CSV exports (`/app/data/*.csv`) and a plain-English question from finance, operations, or growth leadership. There is **no LLM judge** and **no partial credit in the primary metric**: a run passes (`reward = 1.0`) only when every field matches within exact accounting tolerances (`±$0.01` on money, `±0.01` pp on percentages, exact on counts).

On real stores, platform status columns routinely say things that never happened:

<p align="center">
  <img src="figures/real_records_vs_reality.png" width="100%" alt="Four real-store discrepancies: Paid with no money in, Fulfilled never scanned, Changed after checkout, Approved never collected">
</p>

<p align="center">
  <img src="figures/sim_to_real.png" width="54%" alt="Synthetic vs calibrated simulator vs real stores vs hardened cases">
  <img src="figures/hard_tasks.png" width="44%" alt="Hardened real-store task heatmap across Claude Opus 5.5, GPT-6.2 Astra, Gemini 4 Neon, and Grok 4.20">
</p>

<p align="center">
  <img src="figures/every_split.png" width="100%" alt="Task-level solve rate for every model across every SellerBench v1 split">
</p>

---

## Real Customer & Creative Signals Inside Mate Labs Environments

Beyond back-office order ledgers, Mate Labs environments span **15.8M deliveries across 916 live automated marketing flows** and **1.39B storefront product-image exposures**:

<p align="center">
  <img src="figures/marketing_flows.png" width="100%" alt="916 live automated marketing flows across 30 partner brands">
</p>

<p align="center">
  <img src="figures/product_imagery_study.png" width="100%" alt="Main product image backgrounds and add-to-cart rates across 5,344 products at 449 stores">
</p>

<details>
<summary><b>View full SellerBench v1 report cover</b></summary>
<br>
<p align="center">
  <img src="figures/sellerbench_cover.png" width="72%" alt="SellerBench v1 technical report cover">
</p>
</details>

---

## What Is in `tasks/` (18 Flagship Hard Harbor Environments)

Every environment in `tasks/` is audited for zero PII and zero external URLs ([`PRIVACY_AUDIT.json`](PRIVACY_AUDIT.json)) and includes an executable Python oracle solver (`solution/solve.py`) verified to score `1.0`:

| Group | Environments (`tasks/*`) | Frontier Performance Highlight |
|---|---|---|
| **6 Hardened Real Stores (`real_hard`)** | `hard-h06`, `hard-h16`, `hard-h17`, `hard-h19`, `hard-h23`, `hard-h26` | **`0/12` (`0%`)** across Claude Opus 5.5, GPT-6.2 Astra, Gemini 4 Neon, and Grok 4.20 on `h06` (all top 3 hit the same `67.63%` vs `68.14%` portal-credit trap), `h17` (`25%` fields), `h19` (all top 3 miss by exact `$69.95`), and `h23` (multi-currency FX). |
| **6 `0%`-Solve Routine Real Stores (`real_routine`)** | `routine-r08`, `routine-r36`, `routine-r31`, `routine-r11`, `routine-r26`, `routine-r106` | Randomly drawn ordinary real stores where **all four frontier labs scored `0%`** across month-end close (`$4.5k`–`$6.0k` misses on `r36` and `r08`), shipping speed (`r31`, Claude `0/3` fields), customer cohorts (`r11`), refunds (`r26`), and cash collections (`r106`). |
| **2 Real Marketing Tasks (`real_marketing`)** | `marketing-m1-10`, `marketing-m3-01` | Lifecycle email human vs machine opens (`M1` — Claude `0%`) and browse/checkout abandonment offer attribution (`M3` — Gemini `0%`). |
| **4 Multi-Table Synthetic Tasks (`synthetic_dev`)** | `synth-d1003`, `synth-d1041-payout`, `synth-d1041-disputes`, `synth-d1039-support` | Public-safe calibrated stores covering 12-field flash-sale reviews, bank payout vs card-processor `balance_transactions.csv` reconciliation, quarterly chargeback/dispute fees, and 17-field support ticket queues. |

### Harbor v1.4 Directory Layout & Multi-Metric RL Rewards

```text
tasks/<task-name>/
├── task.toml                 # Harbor v1.4 metadata, resource limits, no-network verifier policy
├── instruction.md            # Neutral operator prompt + file manifest -> writes /app/answer.json
├── environment/
│   ├── Dockerfile            # python:3.12-slim + pandas, numpy, duckdb (zero keys/tests inside image)
│   └── data/                 # De-identified relational CSVs + README.md data dictionary
├── tests/                    # Uploaded by Harbor ONLY after agent finishes (network_mode = "no-network")
│   ├── test.sh               # Runs verify.py -> writes /logs/verifier/reward.json + grade_detail.json
│   ├── verify.py             # Exact SellerBench grader (reward, field_score, material_money_error)
│   └── answer_key.json       # Typed ground truth, tolerances, and adjudicated joint readings
└── solution/
    ├── solve.sh              # Reference oracle solution (scores 1.0 on all 18/18 tasks)
    └── solve.py              # Executable Python ledger derivation from /app/data/*.csv
```

Every trial writes rich numeric rewards to `/logs/verifier/reward.json` (parsed natively into Harbor's `VerifierResult.rewards`):
- `reward`: `1.0` iff **every** field matches primary `truth` **or** follows one complete adjudicated joint reading (`readings`), else `0.0`.
- `consistent_field_score`: `0.0`–`1.0` share of fields matching the single best consistent reading (`< 1.0` whenever `reward == 0.0`, preventing RL policies from gaming shaped rewards by mixing incompatible conventions).
- `field_score`: `0.0`–`1.0` share of fields matching any accepted value (exact SellerBench paper field-accuracy metric).
- `fields_right`, `consistent_fields_right`, `fields_total`, and `material_money_error` (`1` if any failing money field misses every accepted reading by `>1%` and `>$1.00`, else `0`).

### Verifier Design & Coupled Joint Readings (`tests/verify.py`)

Real-store exports contain two fundamentally different sources of disagreement:
1. **Record-vs-reality discrepancies (graded strictly):** Cases where platform status columns say something the underlying ledger disproves — e.g. a `$0` replacement draft marked `PAID` via a hand-typed `manual` entry (`h06`, `h19`, `r11`), a `CONFIRMED` label printed before a full cancellation refund and never scanned (`r31`), or an order marked `RETURNED` at the moment of an in-transit refund before carrier delivery (`r26`). Here the exported records settle what actually happened, and only the ground-truth value passes.
2. **Unstated operational conventions (accepted as atomic joint `readings`):** Cases where a natural-language operator prompt leaves an accounting convention implicit — e.g. dating late-synced Faire or TikTok Shop orders by `orders.created_at` (when synced into the store's fulfillment system) vs `orders.processed_at` (when submitted on the marketplace) in `r31`, `r08`, and `h23`, or classifying a `shop_cash` refund under promotional credit vs original payment method in `r26`.

Where a convention moves multiple fields together, `tests/answer_key.json` lists an explicit entry in `readings` (`name`, `reason`, and coupled `fields`). `verify.py` accepts a reading **only as an atomic vector**: all fields moved by that convention must take that reading's values simultaneously (partial/mixed answers fail with `mixed_readings` in `grade_detail.json` and `consistent_field_score < 1.0`). Pass `--strict-primary` to `verify.py` to grade strictly against primary `truth` only.

---

## Quick Start with Harbor

```bash
# 1. Run the 39-check schema, privacy, oracle, and joint-reading verifier test suite
.venv/bin/pytest -v

# 2. Run the Harbor reference oracle across all 18 tasks via Docker
.venv/bin/harbor run -p tasks --agent oracle --n-concurrent 4

# 3. Evaluate Claude Code, Codex, Gemini CLI, OpenHands, or Terminus-2
export ANTHROPIC_API_KEY=...
.venv/bin/harbor run -p tasks --agent claude-code --model anthropic/claude-opus-5-5 --n-concurrent 4

# 4. Scale out to 100+ parallel cloud sandboxes (Daytona / Modal / E2B / GKE)
export DAYTONA_API_KEY=...
.venv/bin/harbor run -p tasks --agent claude-code --model anthropic/claude-opus-5-5 --env daytona --n-concurrent 64

# 5. Convert all 500 synthetic dev tasks into Harbor environments
.venv/bin/python scripts/convert_to_harbor.py --split dev --out tasks_dev500
```
