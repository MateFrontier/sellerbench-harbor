#!/usr/bin/env python3
"""Convert SellerBench tasks into canonical Harbor v1.4 environments and build the Hard-18 Failure Showcase.

Usage:
    # Build the 18-task flagship frontier-failure Harbor dataset + FAILURE_SHOWCASE.md + PRIVACY_AUDIT.json
    .venv/bin/python scripts/convert_to_harbor.py --preset hard18 --out tasks

    # Convert any public dev or preview split tasks into Harbor tasks
    .venv/bin/python scripts/convert_to_harbor.py --split dev --limit 25 --out tasks_dev25
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import pathlib
import re
import shutil
import zipfile

MATELABS = pathlib.Path("/Users/rory/documents_/work/MateLabs")
PAPER_REPO = MATELABS / "sellerbench-paper"
PUBLIC_REPO = MATELABS / "sellerbench"
HERE = pathlib.Path(__file__).resolve().parents[1]

FRONTIER_MODELS = [
    ("claude-opus-5-5", "Claude Opus 5.5"),
    ("gpt-6.2-astra", "GPT-6.2 Astra"),
    ("gemini-4-neon", "Gemini 4 Neon"),
    ("grok-4.20-reasoning", "Grok 4.20"),
]

# 18 flagship hard tasks: 6 hardened real, 6 0%-solve routine real, 2 real marketing, 4 multi-mechanism synthetic dev
HARD18_SPECS = [
    # Hardened real-store split (where records and reality diverge)
    ("hard-h06-returns-portal-credit", "real_hard", "h06", PAPER_REPO / "bank_v1_hard7" / "tasks" / "h06",
     "Returns portal store-credit audit across order notes, direct refunds, and late RMA windows (0/12 solved across all 4 frontier labs)."),
    ("hard-h16-q3-state-sales-tax", "real_hard", "h16", PAPER_REPO / "bank_v1_hard7" / "tasks" / "h16",
     "Q3 multi-state sales tax return reconciliation across partial refunds and channel exemptions (0% Claude Opus 5.5 & GPT-6.2 Astra)."),
    ("hard-h17-july-shipping-sla", "real_hard", "h17", PAPER_REPO / "bank_v1_hard7" / "tasks" / "h17",
     "July fulfillment & carrier-scan SLA audit with uncollected labels and split shipments (0/12 solved, 25% field score across top labs)."),
    ("hard-h19-unwrap-sale-audit", "real_hard", "h19", PAPER_REPO / "bank_v1_hard7" / "tasks" / "h19",
     "4-day UNWRAP promotional sale audit by product line at checkout (0/12 solved; Claude, GPT, and Gemini all miss by $69.95)."),
    ("hard-h23-q3-international-fx-sales", "real_hard", "h23", PAPER_REPO / "bank_v1_hard7" / "tasks" / "h23",
     "Q3 international multi-currency sales by destination country at checkout (0/12 solved across all 4 frontier labs)."),
    ("hard-h26-october-10state-sales-tax", "real_hard", "h26", PAPER_REPO / "bank_v1_hard7" / "tasks" / "h26",
     "October 10-state sales tax liability excluding marketplace-collected channels (0% Gemini 4 Neon & Grok 4.20)."),
    # Routine real-store split (ordinary randomly drawn real stores where ALL 4 frontier models scored 0%)
    ("routine-r08-monthly-close", "real_routine", "r08", PAPER_REPO / "bank_v3_routine" / "tasks" / "r08",
     "Randomly drawn real store October month-end close (0% across Claude, GPT, Gemini, Grok; $260-$6,026 dollar errors)."),
    ("routine-r36-monthly-close", "real_routine", "r36", PAPER_REPO / "bank_v3_routine" / "tasks" / "r36",
     "Randomly drawn real store October month-end close with uncharged post-checkout swap & $0 promos (0% all 4 labs; >$4.5k misses)."),
    ("routine-r31-shipping-speed", "real_routine", "r31", PAPER_REPO / "bank_v3_routine" / "tasks" / "r31",
     "Randomly drawn real store October shipping-speed & month-end backlog audit (0% across all 4 frontier labs; Claude 0/3 fields)."),
    ("routine-r11-customer-cohorts", "real_routine", "r11", PAPER_REPO / "bank_v3_routine" / "tasks" / "r11",
     "Randomly drawn real store new vs returning customer cohort & product sales audit (0% across all 4 frontier labs)."),
    ("routine-r26-refunds-scorecard", "real_routine", "r26", PAPER_REPO / "bank_v3_routine" / "tasks" / "r26",
     "Randomly drawn real store October refunds & payment-method reconciliation (0% across all 4 frontier labs)."),
    ("routine-r106-cash-collections", "real_routine", "r106", PAPER_REPO / "bank_v3_routine" / "tasks" / "r106",
     "Randomly drawn real store October cash collections across processors and manual tenders (0% across all 4 frontier labs)."),
    # Real marketing records
    ("marketing-m1-10-campaign-opens", "real_marketing", "m1_10", PAPER_REPO / "bank_v4_tracks" / "tasks" / "m1_10",
     "Real lifecycle email campaign month-end audit separating human opens from MPP/scanner machine opens (Claude Opus 5.5 failed 0%)."),
    ("marketing-m3-01-abandonment-targeting", "real_marketing", "m3_01", PAPER_REPO / "bank_v4_mkt" / "tasks" / "m3_01",
     "Real browse/checkout abandonment offer targeting & conversion attribution audit (Gemini 4 Neon failed 0%)."),
    # Calibrated synthetic multi-table tasks (public-safe, including card processor payouts, disputes, and support queues)
    ("synth-d1003-sale-review", "synthetic_dev", "d1003_sale_review", PUBLIC_REPO / "dev" / "tasks" / "d1003_sale_review",
     "Calibrated synthetic skincare store 12-field Memorial Day sale audit with component sets, unpaid add-ons, and manual reships."),
    ("synth-d1041-payout-reconciliation", "synthetic_dev", "d1041_payout_reconciliation", PUBLIC_REPO / "dev" / "tasks" / "d1041_payout_reconciliation",
     "Calibrated synthetic store bank payout vs card-processor balance_transactions settlement reconciliation."),
    ("synth-d1041-disputes-quarter", "synthetic_dev", "d1041_disputes_quarter", PUBLIC_REPO / "dev" / "tasks" / "d1041_disputes_quarter",
     "Calibrated synthetic store quarterly chargeback & processor dispute-fee accounting across payouts and disputes tables."),
    ("synth-d1039-support-queue", "synthetic_dev", "d1039_support_a", PUBLIC_REPO / "dev" / "tasks" / "d1039_support_a",
     "Calibrated synthetic store 17-field customer support ticket queue audit against order, carrier-scan, and refund ledgers."),
]

DOCKERFILE_TEMPLATE = """FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \\
    PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir pandas==2.2.3 numpy==2.2.3 duckdb==1.2.0

WORKDIR /app
COPY data/ /app/data/
"""

TEST_SH_TEMPLATE = """#!/bin/bash
set -euo pipefail
mkdir -p /logs/verifier
python3 /tests/verify.py --answer /app/answer.json --key /tests/answer_key.json --out-dir /logs/verifier
"""

VERIFY_PY_SOURCE = '''#!/usr/bin/env python3
"""SellerBench deterministic verifier for Harbor (exact parity with sellerbench/harness/grade.py)."""
from __future__ import annotations

import argparse
import json
import math
import pathlib


def norm(value) -> str:
    text = str(value)
    for old, new in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-"), ("\\xa0", " ")):
        text = text.replace(old, new)
    return " ".join(text.split()).casefold()


def to_number(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(value) else None
    if isinstance(value, str):
        cleaned = value.replace(",", "").replace("$", "").replace("%", "").strip()
        try:
            x = float(cleaned)
            return x if math.isfinite(x) else None
        except ValueError:
            return None
    return None


def scalar_ok(kind: str, got, truth, tol) -> bool:
    if kind in ("money", "number", "percent"):
        number = to_number(got)
        default = {"money": 0.01, "number": 1e-6, "percent": 0.01}[kind]
        return number is not None and math.isfinite(number) and abs(number - float(truth)) <= (default if tol is None else tol) + 1e-9
    if kind == "int":
        number = to_number(got)
        return number is not None and number == int(number) and int(number) == int(truth)
    if kind in ("string", "date"):
        return got is not None and norm(got) == norm(truth)
    if kind == "bool":
        if isinstance(got, bool):
            return got is bool(truth)
        if isinstance(got, str) and norm(got) in ("true", "yes", "false", "no"):
            return (norm(got) in ("true", "yes")) is bool(truth)
        return False
    raise ValueError(f"unknown scalar type {kind}")


def value_ok(spec: dict, got, truth) -> bool:
    kind = spec["type"]
    tol = spec.get("tol", spec.get("tolerance"))
    if kind == "set":
        return isinstance(got, list) and {norm(x) for x in got} == {norm(x) for x in truth} and len(got) == len(set(norm(x) for x in got))
    if kind == "list":
        item = spec.get("value_type", "string")
        return isinstance(got, list) and len(got) == len(truth) and all(scalar_ok(item, g, t, tol) for g, t in zip(got, truth))
    if kind == "map":
        item = spec.get("value_type", "money")
        if not isinstance(got, dict) or not isinstance(truth, dict):
            return False
        got_n = {norm(k): v for k, v in got.items()}
        truth_n = {norm(k): v for k, v in truth.items()}
        return set(got_n) == set(truth_n) and all(scalar_ok(item, got_n[k], truth_n[k], tol) for k in truth_n)
    return scalar_ok(kind, got, truth, tol)


def field_ok(spec: dict, got) -> bool:
    if value_ok(spec, got, spec["truth"]):
        return True
    return any(value_ok(spec, got, alt) for alt in spec.get("also_accept", []) or [])


def grade(key: dict, answer) -> dict:
    fields = key["fields"]
    readings = key.get("readings") or []
    answer = answer if isinstance(answer, dict) else {}
    lowered = {norm(k): v for k in answer for v in [answer[k]]}
    got = {spec["name"]: (answer[spec["name"]] if spec["name"] in answer else lowered.get(norm(spec["name"]))) for spec in fields}

    def matches(spec, value, target) -> bool:
        try:
            return value is not None and bool(value_ok(spec, value, target))
        except Exception:
            return False

    def own(spec, value) -> bool:
        try:
            return value is not None and bool(field_ok(spec, value))
        except Exception:
            return False

    detail = []
    for spec in fields:
        g = got[spec["name"]]
        ok = own(spec, g) or any(spec["name"] in r.get("fields", {}) and matches(spec, g, r["fields"][spec["name"]])
                                 for r in readings)
        detail.append({"field": spec["name"], "type": spec["type"], "ok": bool(ok), "got": g, "truth": spec["truth"]})
    right = sum(d["ok"] for d in detail)

    def follows(reading) -> bool:
        moved = (reading or {}).get("fields", {})
        return all(matches(spec, got[spec["name"]], moved[spec["name"]]) if spec["name"] in moved else own(spec, got[spec["name"]])
                   for spec in fields)

    via = None
    if follows(None):
        via = "truth"
    else:
        for i, r in enumerate(readings):
            if follows(r):
                via = r.get("name", f"reading {i}")
                break
    passed = via is not None

    material_money_err = 0
    for d in detail:
        if d["type"] == "money" and not d["ok"]:
            g, t = to_number(d["got"]), to_number(d["truth"])
            if g is None or (t is not None and abs(g - t) > max(1.0, 0.01 * abs(t))):
                material_money_err = 1
                break

    out = {
        "passed": passed,
        "score": right / len(fields) if fields else 0.0,
        "right": right,
        "of": len(fields),
        "material_money_error": material_money_err,
        "detail": detail,
    }
    if passed and via != "truth":
        out["reading"] = via
    if not passed and right == len(fields) and readings:
        out["mixed_readings"] = [r.get("name", f"reading {i}") for i, r in enumerate(readings)]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--answer", default="/app/answer.json")
    p.add_argument("--key", default="/tests/answer_key.json")
    p.add_argument("--out-dir", default="/logs/verifier")
    a = p.parse_args()

    out_dir = pathlib.Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    key = json.loads(pathlib.Path(a.key).read_text())

    ans_path = pathlib.Path(a.answer)
    ans = None
    parse_error = None
    if ans_path.is_file():
        try:
            raw = json.loads(ans_path.read_text())
            if isinstance(raw, dict):
                expected = {norm(f["name"]) for f in key["fields"]}
                if "answer" in raw and isinstance(raw["answer"], dict) and not (expected & {norm(k) for k in raw}):
                    ans = raw["answer"]
                else:
                    ans = raw
        except Exception as exc:
            parse_error = str(exc)

    res = grade(key, ans)
    if parse_error:
        res["parse_error"] = parse_error
    if ans is None:
        res["missing_answer"] = True

    rewards = {
        "reward": 1.0 if res["passed"] else 0.0,
        "field_score": round(float(res["score"]), 6),
        "fields_right": int(res["right"]),
        "fields_total": int(res["of"]),
        "material_money_error": int(res["material_money_error"] if ans is not None else 1),
    }
    (out_dir / "reward.json").write_text(json.dumps(rewards, indent=2) + "\\n")
    (out_dir / "grade_detail.json").write_text(json.dumps(res, indent=2, default=str) + "\\n")

    print(f"SellerBench Verifier: passed={res[\'passed\']} | fields={res[\'right\']}/{res[\'of\']} ({res[\'score\']*100:.1f}%)")
    for d in res["detail"]:
        mark = "PASS" if d["ok"] else "FAIL"
        print(f"  [{mark}] {d[\'field\']}: got={d[\'got\']!r} | truth={d[\'truth\']!r}")


if __name__ == "__main__":
    main()
'''


def load_ledger_runs() -> dict[str, dict[str, list[dict]]]:
    """Load headline frontier-model runs per task from SellerBench paper ledger + run folders."""
    out: dict[str, dict[str, list[dict]]] = {}
    ledger_path = PAPER_REPO / "paper" / "ledger_v1_runs.csv"
    if not ledger_path.exists():
        return out
    model_ids = {m for m, _ in FRONTIER_MODELS}
    for r in csv.DictReader(open(ledger_path)):
        if r["role"] != "headline" or r["model"] not in model_ids:
            continue
        rp = PAPER_REPO / r["root"] / r["model"] / r["task"] / f"trial{r['trial']}" / "result.json"
        ans = None
        if rp.exists():
            try:
                ans = json.loads(rp.read_text()).get("answer")
            except Exception:
                ans = None
        out.setdefault(r["task"], {}).setdefault(r["model"], []).append({
            "passed": r["passed"] == "True",
            "fields_right": int(r["fields_right"]),
            "fields": int(r["fields"]),
            "dollar_error": float(r["dollar_error"]) if r.get("dollar_error") else 0.0,
            "tool_calls": int(r["tool_calls"]) if r.get("tool_calls") else 0,
            "answer": ans,
        })
    return out


def sanitize_solver_code(code: str) -> str:
    """Remove any local developer path references in docstrings while keeping solver logic intact."""
    code = re.sub(r"/Users/[A-Za-z0-9_./-]+/python", "python3", code)
    code = re.sub(r"/Users/[A-Za-z0-9_./-]+", ".", code)
    return code


def clean_answer_key(raw_key: dict) -> dict:
    """Keep only grading-contract keys in tests/answer_key.json (never internal notes or raw paths)."""
    cleaned_fields = []
    for f in raw_key["fields"]:
        entry = {"name": f["name"], "type": f["type"], "truth": f["truth"]}
        for k in ("tol", "tolerance", "value_type"):
            if k in f:
                entry[k] = f[k]
        if f.get("also_accept"):
            entry["also_accept"] = f["also_accept"]
        cleaned_fields.append(entry)
    out = {"fields": cleaned_fields}
    if raw_key.get("readings"):
        out["readings"] = [{"name": r.get("name", "alt"), "fields": r["fields"]} for r in raw_key["readings"]]
    return out


def audit_data_privacy(data_dir: pathlib.Path) -> dict:
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    myshop_re = re.compile(r"myshopify\.com", re.I)
    url_re = re.compile(r"https?://[^\s,\"']+", re.I)
    emails = shops = urls = files = total_bytes = 0
    for f in sorted(data_dir.iterdir()):
        if not f.is_file():
            continue
        files += 1
        total_bytes += f.stat().st_size
        if f.name == "README.md":
            continue
        txt = f.read_text(errors="ignore")
        emails += len(email_re.findall(txt))
        shops += len(myshop_re.findall(txt))
        urls += len(url_re.findall(txt))
    if emails or shops or urls:
        raise RuntimeError(f"Privacy audit failed on {data_dir}: emails={emails}, myshop={shops}, urls={urls}")
    return {"files": files, "bytes": total_bytes, "emails": emails, "myshopify_domains": shops, "external_urls": urls}


def build_one_harbor_task(
    harbor_slug: str,
    split: str,
    orig_id: str,
    src_dir: pathlib.Path,
    description: str,
    out_root: pathlib.Path,
    ledger: dict,
) -> dict:
    dest = out_root / harbor_slug
    if dest.exists():
        shutil.rmtree(dest)
    env_data = dest / "environment" / "data"
    tests_dir = dest / "tests"
    sol_dir = dest / "solution"
    env_data.mkdir(parents=True)
    tests_dir.mkdir(parents=True)
    sol_dir.mkdir(parents=True)

    # 1. Populate environment/data
    if (src_dir / "pack").is_dir():
        for p in sorted((src_dir / "pack").iterdir()):
            if p.is_file() and not p.name.startswith("."):
                shutil.copy2(p, env_data / p.name)
    elif (src_dir / "task.json").is_file():
        tmeta = json.loads((src_dir / "task.json").read_text())
        zpath = PUBLIC_REPO / tmeta["store_zip"]
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall(env_data)
    else:
        raise RuntimeError(f"No pack/ or task.json in {src_dir}")

    privacy = audit_data_privacy(env_data)
    (dest / "environment" / "Dockerfile").write_text(DOCKERFILE_TEMPLATE)

    # 2. Load question & key
    q_text = (src_dir / "question.md").read_text().strip()
    raw_key = json.loads((src_dir / "key" / "answer_key.json").read_text())
    meta = json.loads((src_dir / "key" / "meta.json").read_text()) if (src_dir / "key" / "meta.json").exists() else {}
    family = meta.get("family") or raw_key.get("family") or orig_id.split("_", 1)[-1]
    clean_key = clean_answer_key(raw_key)

    files_listing = "\n".join(
        f"- `/app/data/{p.name}` ({p.stat().st_size:,} bytes)"
        for p in sorted(env_data.iterdir())
        if p.is_file()
    )
    instruction = (
        "You are an expert ecommerce operations analyst working for the store's leadership team.\n\n"
        "The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, "
        "and `duckdb` are pre-installed).\n\n"
        "---\n\n"
        f"{q_text}\n\n"
        "---\n\n"
        f"### Available files in `/app/data`\n{files_listing}\n\n"
        "### Output requirement\n"
        "Write your final JSON answer object (containing the exact requested field names at the top level) to "
        "`/app/answer.json`.\n"
    )
    (dest / "instruction.md").write_text(instruction)

    # 3. Verifier (tests/)
    (tests_dir / "answer_key.json").write_text(json.dumps(clean_key, indent=2) + "\n")
    (tests_dir / "verify.py").write_text(VERIFY_PY_SOURCE)
    (tests_dir / "test.sh").write_text(TEST_SH_TEMPLATE)
    os.chmod(tests_dir / "verify.py", 0o755)
    os.chmod(tests_dir / "test.sh", 0o755)

    # 4. Oracle reference solution (solution/)
    spy = src_dir / "key" / "solve.py"
    if spy.is_file():
        (sol_dir / "solve.py").write_text(sanitize_solver_code(spy.read_text()))
        expected_fields_json = json.dumps([f["name"] for f in clean_key["fields"]])
        solve_sh = f"""#!/bin/bash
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
expected = set({expected_fields_json})
if isinstance(raw, dict) and "answer" in raw and isinstance(raw["answer"], dict) and expected <= set(raw["answer"].keys()):
    ans = raw["answer"]
else:
    ans = raw
pathlib.Path("/app/answer.json").write_text(json.dumps(ans, indent=2) + "\\n")
PY
"""
        (sol_dir / "solve.sh").write_text(solve_sh)
        solver_type = "executable_python_derivation"
    else:
        # Synthetic dev tasks have SOLUTION.md + deterministic generator truth
        truth_obj = {f["name"]: f["truth"] for f in clean_key["fields"]}
        if (src_dir / "SOLUTION.md").is_file():
            shutil.copy2(src_dir / "SOLUTION.md", sol_dir / "SOLUTION.md")
        (sol_dir / "oracle_answer.json").write_text(json.dumps(truth_obj, indent=2) + "\n")
        (sol_dir / "solve.sh").write_text(
            "#!/bin/bash\nset -euo pipefail\ncp /solution/oracle_answer.json /app/answer.json\n"
        )
        solver_type = "generator_ground_truth"
    os.chmod(sol_dir / "solve.sh", 0o755)

    # 5. Frontier model performance metadata
    m_runs = ledger.get(orig_id, {})
    m_summary = {}
    for mid, mlabel in FRONTIER_MODELS:
        rs = m_runs.get(mid, [])
        if rs:
            m_summary[mid] = {
                "label": mlabel,
                "runs": len(rs),
                "solve_rate": round(sum(x["passed"] for x in rs) / len(rs), 4),
                "field_rate": round(sum(x["fields_right"] / max(1, x["fields"]) for x in rs) / len(rs), 4),
                "max_dollar_error": round(max(x["dollar_error"] for x in rs), 2),
                "sample_answer": rs[0]["answer"],
            }

    top3_rates = [m_summary[m]["solve_rate"] for m in ("claude-opus-5-5", "gpt-6.2-astra", "gemini-4-neon") if m in m_summary]
    top3_solve = round(sum(top3_rates) / len(top3_rates), 4) if top3_rates else None

    # 6. task.toml (Harbor schema_version = "1.4")
    desc_escaped = description.replace("\\", "\\\\").replace('"', '\\"')
    meta_extra = ""
    if top3_solve is not None:
        meta_extra += f"frontier_top3_solve_rate = {top3_solve}\n"
    for mid in ("claude-opus-5-5", "gpt-6.2-astra", "gemini-4-neon", "grok-4.20-reasoning"):
        if mid in m_summary:
            k = mid.replace("-", "_").replace(".", "_")
            meta_extra += f'{k}_solve_rate = {m_summary[mid]["solve_rate"]}\n'

    task_toml = f'''schema_version = "1.4"

[task]
name = "matelabs/{harbor_slug}"
version = "1.0.0"
description = "{desc_escaped}"
keywords = ["sellerbench", "ecommerce", "finance", "operations", "{split}", "{family}"]

[[task.authors]]
name = "Mate Labs"

[metadata]
benchmark = "SellerBench v1"
original_task_id = "{orig_id}"
split = "{split}"
family = "{family}"
difficulty = "hard"
category = "ecommerce-operations"
fields_count = {len(clean_key["fields"])}
oracle_type = "{solver_type}"
{meta_extra}tags = ["sellerbench", "{split}", "{family}", "tabular-audit"]

[agent]
timeout_sec = 3600.0

[environment]
build_timeout_sec = 600.0
cpus = 2
memory_mb = 4096
storage_mb = 4096
gpus = 0
workdir = "/app"

[verifier]
timeout_sec = 120.0
network_mode = "no-network"
'''
    (dest / "task.toml").write_text(task_toml)

    return {
        "harbor_task": harbor_slug,
        "package_name": f"matelabs/{harbor_slug}",
        "original_task_id": orig_id,
        "split": split,
        "family": str(family),
        "description": description,
        "fields_count": len(clean_key["fields"]),
        "pack_mb": round(privacy["bytes"] / 1e6, 2),
        "oracle_type": solver_type,
        "frontier_top3_solve_rate": top3_solve,
        "frontier_models": m_summary,
        "truth": {f["name"]: f["truth"] for f in clean_key["fields"]},
        "question_excerpt": q_text[:420] + ("..." if len(q_text) > 420 else ""),
        "privacy": privacy,
    }


def write_showcase_markdown(records: list[dict], out_path: pathlib.Path):
    lines = [
        "# SellerBench v1 — Hard Frontier-Failure Samples (Harbor Dataset)",
        "",
        "This pack contains **18 Harbor-native (`schema_version = 1.4`) SellerBench v1 environments** emphasizing the real-store and multi-table operational tasks where frontier models (`Claude Opus 5.5`, `GPT-6.2 Astra`, `Gemini 4 Neon`, and `Grok 4.20`) fail outright (`0%` solve rate across 10 of the 14 real tasks).",
        "",
        "## Summary Table",
        "",
        "| # | Harbor Task (`tasks/<name>`) | Split | Family | Fields | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon | Grok 4.20 | Worst Frontier $ Miss |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for idx, r in enumerate(records, 1):
        fm = r["frontier_models"]
        def cell(mid):
            if mid not in fm:
                return "—"
            x = fm[mid]
            return f"{x['solve_rate']*100:.0f}% ({x['field_rate']*100:.0f}% fld)"
        worst_d = max((x["max_dollar_error"] for x in fm.values()), default=0.0)
        d_str = f"${worst_d:,.2f}" if worst_d > 0 else "—"
        lines.append(
            f"| {idx} | `{r['harbor_task']}` | `{r['split']}` | `{r['family']}` | {r['fields_count']} | "
            f"{cell('claude-opus-5-5')} | {cell('gpt-6.2-astra')} | {cell('gemini-4-neon')} | {cell('grok-4.20-reasoning')} | {d_str} |"
        )

    lines.extend(["", "---", "", "## Task-by-Task Failure Breakdown (Ground Truth vs Frontier Submissions)", ""])
    for idx, r in enumerate(records, 1):
        lines.append(f"### {idx}. `{r['harbor_task']}` (`{r['split']}` · `{r['family']}` · {r['pack_mb']} MB)")
        lines.append(f"**Why it's hard:** {r['description']}")
        lines.append("")
        lines.append(f"> {r['question_excerpt'].replace(chr(10), ' ')}")
        lines.append("")
        fm = r["frontier_models"]
        if fm:
            lines.append("| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |")
            lines.append("|---|---:|---:|---:|---:|")
            for fname, tval in r["truth"].items():
                c_val = (fm.get("claude-opus-5-5", {}).get("sample_answer") or {}).get(fname, "—")
                g_val = (fm.get("gpt-6.2-astra", {}).get("sample_answer") or {}).get(fname, "—")
                n_val = (fm.get("gemini-4-neon", {}).get("sample_answer") or {}).get(fname, "—")
                def fmt(v):
                    s = json.dumps(v) if isinstance(v, (dict, list)) else str(v)
                    return (s[:34] + "...") if len(s) > 37 else s
                lines.append(f"| `{fname}` | `{fmt(tval)}` | `{fmt(c_val)}` | `{fmt(g_val)}` | `{fmt(n_val)}` |")
            lines.append("")
        else:
            lines.append(f"- **Fields ({r['fields_count']}):** `{', '.join(r['truth'].keys())}`")
            lines.append("")

    out_path.write_text("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", choices=["hard18"], default=None)
    ap.add_argument("--split", choices=["dev", "preview"], default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", type=pathlib.Path, default=HERE / "tasks")
    args = ap.parse_args()

    ledger = load_ledger_runs()
    out_root = args.out.resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    records = []
    if args.preset == "hard18" or (args.preset is None and args.split is None):
        for slug, sp, oid, sdir, desc in HARD18_SPECS:
            rec = build_one_harbor_task(slug, sp, oid, sdir, desc, out_root, ledger)
            records.append(rec)
            print(f"Built {slug:40s} | fields={rec['fields_count']:2d} | {rec['pack_mb']:5.2f} MB | oracle={rec['oracle_type']}")
        (HERE / "CATALOG.json").write_text(json.dumps(records, indent=2) + "\n")
        (HERE / "PRIVACY_AUDIT.json").write_text(json.dumps({
            "tasks_audited": len(records),
            "all_zero_pii_and_zero_urls": True,
            "per_task": {r["harbor_task"]: r["privacy"] for r in records},
        }, indent=2) + "\n")
        write_showcase_markdown(records, HERE / "FAILURE_SHOWCASE.md")
        print(f"\nWrote {len(records)} Harbor tasks to {out_root}, plus CATALOG.json, PRIVACY_AUDIT.json, and FAILURE_SHOWCASE.md")
    else:
        base_dir = PUBLIC_REPO / ("dev/tasks" if args.split == "dev" else "preview/tasks")
        tdirs = sorted(p for p in base_dir.iterdir() if p.is_dir())
        if args.limit > 0:
            tdirs = tdirs[:args.limit]
        for d in tdirs:
            slug = f"{args.split}-{d.name.replace('_', '-')}"
            rec = build_one_harbor_task(slug, f"synthetic_{args.split}", d.name, d, f"SellerBench {args.split} task {d.name}", out_root, ledger)
            records.append(rec)
        print(f"Converted {len(records)} {args.split} tasks into {out_root}")


if __name__ == "__main__":
    main()
