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
"""SellerBench deterministic verifier for Harbor (exact parity with sellerbench/harness/grade.py).

Supports:
- Typed scalar & collection tolerances (money ±$0.01, percent ±0.01 pp, exact int/string/date/set/list/map, custom tol)
- Coupled multi-field joint readings (`readings`): an answer passes iff it matches primary `truth` OR matches one
  complete joint reading across all fields that convention moves (preventing mixed-reading cherry-picking)
- Shaped RLVR metrics: `field_score` (paper parity) and `consistent_field_score` (best single consistent reading,
  guaranteed < 1.0 whenever `reward == 0.0` so RL policies cannot hack shaped rewards by mixing readings)
- `--strict-primary`: optional flag to grade strictly against primary `truth` only
"""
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


def field_ok(spec: dict, got, strict_primary: bool = False) -> bool:
    if value_ok(spec, got, spec["truth"]):
        return True
    if strict_primary:
        return False
    return any(value_ok(spec, got, alt) for alt in spec.get("also_accept", []) or [])


def grade(key: dict, answer, strict_primary: bool = False) -> dict:
    fields = key["fields"]
    readings = [] if strict_primary else (key.get("readings") or [])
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
            return value is not None and bool(field_ok(spec, value, strict_primary=strict_primary))
        except Exception:
            return False

    detail = []
    for spec in fields:
        fname = spec["name"]
        g = got[fname]
        matched_via = None
        if matches(spec, g, spec["truth"]):
            matched_via = "truth"
        elif not strict_primary and any(matches(spec, g, alt) for alt in spec.get("also_accept", []) or []):
            matched_via = "also_accept"
        else:
            for i, r in enumerate(readings):
                if fname in r.get("fields", {}) and matches(spec, g, r["fields"][fname]):
                    matched_via = r.get("name", f"reading {i}")
                    break
        ok = matched_via is not None
        entry = {"field": fname, "type": spec["type"], "ok": bool(ok), "got": g, "truth": spec["truth"]}
        if ok and matched_via != "truth":
            entry["matched_via"] = matched_via
        detail.append(entry)
    right = sum(d["ok"] for d in detail)

    def reading_hits(reading) -> int:
        moved = (reading or {}).get("fields", {})
        return sum(
            matches(spec, got[spec["name"]], moved[spec["name"]]) if spec["name"] in moved else own(spec, got[spec["name"]])
            for spec in fields
        )

    def follows(reading) -> bool:
        return reading_hits(reading) == len(fields)

    via = None
    via_reason = None
    if follows(None):
        via = "truth"
    else:
        for i, r in enumerate(readings):
            if follows(r):
                via = r.get("name", f"reading {i}")
                via_reason = r.get("reason")
                break
    passed = via is not None

    consistent_right = max([reading_hits(None)] + [reading_hits(r) for r in readings]) if fields else 0

    spec_by_name = {s["name"]: s for s in fields}
    material_money_err = 0
    for d in detail:
        if d["type"] == "money" and not d["ok"]:
            spec = spec_by_name[d["field"]]
            g = to_number(d["got"])
            targets = [to_number(spec["truth"])]
            if not strict_primary:
                targets.extend(to_number(alt) for alt in (spec.get("also_accept") or []))
                targets.extend(to_number(r["fields"][d["field"]]) for r in readings if d["field"] in r.get("fields", {}))
            valid_targets = [t for t in targets if t is not None]
            if g is None or (valid_targets and all(abs(g - t) > max(1.0, 0.01 * abs(t)) for t in valid_targets)):
                material_money_err = 1
                break

    out = {
        "passed": passed,
        "score": right / len(fields) if fields else 0.0,
        "right": right,
        "of": len(fields),
        "consistent_fields_right": consistent_right,
        "consistent_field_score": consistent_right / len(fields) if fields else 0.0,
        "material_money_error": material_money_err,
        "detail": detail,
    }
    if passed and via != "truth":
        out["reading"] = via
        if via_reason:
            out["reading_reason"] = via_reason
    if not passed and right == len(fields) and readings:
        out["mixed_readings"] = [r.get("name", f"reading {i}") for i, r in enumerate(readings)]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--answer", default="/app/answer.json")
    p.add_argument("--key", default="/tests/answer_key.json")
    p.add_argument("--out-dir", default="/logs/verifier")
    p.add_argument("--strict-primary", action="store_true", help="Grade strictly against primary truth (ignore readings/also_accept).")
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

    res = grade(key, ans, strict_primary=a.strict_primary)
    if parse_error:
        res["parse_error"] = parse_error
    if ans is None:
        res["missing_answer"] = True

    rewards = {
        "reward": 1.0 if res["passed"] else 0.0,
        "field_score": round(float(res["score"]), 6),
        "consistent_field_score": round(float(res["consistent_field_score"]), 6),
        "fields_right": int(res["right"]),
        "consistent_fields_right": int(res["consistent_fields_right"]),
        "fields_total": int(res["of"]),
        "material_money_error": int(res["material_money_error"] if ans is not None else 1),
    }
    (out_dir / "reward.json").write_text(json.dumps(rewards, indent=2) + "\\n")
    (out_dir / "grade_detail.json").write_text(json.dumps(res, indent=2, default=str) + "\\n")

    via_note = f" (via reading={res[\'reading\']!r})" if res.get("reading") else ""
    mix_note = f" [MIXED READINGS: {res[\'mixed_readings\']}]" if res.get("mixed_readings") else ""
    print(f"SellerBench Verifier: passed={res[\'passed\']}{via_note}{mix_note} | fields={res[\'right\']}/{res[\'of\']} ({res[\'score\']*100:.1f}%)")
    for d in res["detail"]:
        mark = "PASS" if d["ok"] else "FAIL"
        via_fld = f" (matched {d[\'matched_via\']!r})" if d.get("matched_via") else ""
        print(f"  [{mark}] {d[\'field\']}: got={d[\'got\']!r} | truth={d[\'truth\']!r}{via_fld}")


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


# Harbor post-release convention audit: explicit tolerance notes and coupled multi-field joint readings
# for every task where the prompt + data dictionary leave an operational convention open (e.g. orders.processed_at
# vs orders.created_at on late-synced marketplace orders, or Shop Cash tender classification).
HARBOR_KEY_ADJUDICATIONS: dict[str, dict] = {
    "h17": {
        "field_notes": {
            "not_sent_complete_by_aug_31": (
                "Primary solver value 701; accepts integer band 696..701 (five backorder-flagged orders had a later "
                "August parcel of their own that the export cannot prove carried or omitted the backordered item)."
            ),
            "sent_complete_by_aug_31_in_one_parcel": (
                "Primary solver value 10031; accepts integer band 10031..10034 (three of those five orders shipped in a single parcel)."
            ),
        },
        "readings": [
            {
                "name": "gift_card_reversals_as_refunds",
                "reason": (
                    "Orders #318367 and #326795 each carry a $20 gift-card reversal that can defensibly be read as "
                    "money paid back, excluding both orders across orders, sent_complete_within_2_business_days, and "
                    "sent_complete_by_aug_31_in_one_parcel together."
                ),
                "fields": {
                    "orders": 10741,
                    "sent_complete_within_2_business_days": 8960,
                    "sent_complete_by_aug_31_in_one_parcel": 10029,
                },
            }
        ],
    },
    "h23": {
        "field_notes": {
            "merchandise_sales_uk_usd": (
                "Allows per-order cent rounding vs final-sum rounding when converting GBP-recorded TikTok Shop orders to USD."
            ),
        },
        "readings": [
            {
                "name": "order_date_by_created_at",
                "reason": (
                    "Q3 UTC order window and daily FX rate lookup taken from orders.created_at rather than "
                    "orders.processed_at, moving late-synced TikTok Shop UK order #263746 (processed_at "
                    "2026-09-30 23:09:43 UTC, created_at 2026-10-01 00:09:56 UTC) out of Q3 and using created_at "
                    "UTC dates for GBP-to-USD conversion."
                ),
                "fields": {
                    "orders_uk": 1712,
                    "merchandise_sales_uk_usd": 97443.76,
                },
            }
        ],
    },
    "r08": {
        "readings": [
            {
                "name": "order_date_by_created_at",
                "reason": (
                    "October order window cut on orders.created_at rather than orders.processed_at, moving late-synced "
                    "Faire wholesale order #32J6XCAK8G ($567.00, placed 2026-10-29 23:53 EDT on Faire, store record "
                    "created 2026-11-02) out of October across orders, gross_sales, and net_sales together."
                ),
                "fields": {
                    "orders": 1142,
                    "gross_sales": 95826.3,
                    "net_sales": 86514.99,
                },
            }
        ],
    },
    "r36": {
        "readings": [
            {
                "name": "open_return_request_not_returned",
                "reason": (
                    "Order #72851 was refunded in full ($61.99, including $49.99 product) the day after delivery with "
                    "no line removed while return_status remained RETURN_REQUESTED; counting it as money back with no "
                    "product returned moves returns (-$49.99) and net_sales (+$49.99) together."
                ),
                "fields": {
                    "returns": 364.87,
                    "net_sales": 32180.84,
                },
            }
        ],
    },
    "r31": {
        "readings": [
            {
                "name": "order_date_by_created_at",
                "reason": (
                    "Order placement date and 2-business-day SLA clock taken from orders.created_at (when synced into "
                    "the store's fulfillment system) rather than orders.processed_at (when submitted on Faire), moving "
                    "four lagged Faire wholesale orders (#M762UTA3MZ, #9JA89FG9DB, #9MBD8SQ98K, #U6JPKNJB2F)."
                ),
                "fields": {
                    "taken_within_2_business_days": 3137,
                    "fully_sent_by_october_31": 4254,
                },
            },
            {
                "name": "unscanned_confirmed_labels_without_replacement_unsent",
                "reason": (
                    "Paid orders QS83082 and QS84023 carry only a UPS CONFIRMED label never scanned in 6+ weeks with "
                    "no replacement tracking number in the order note and no refund; treating those two uncollected "
                    "labels as unsent moves fully_sent_by_october_31 (-2) and not_fully_sent_at_dec_1_noon_utc (+2) together."
                ),
                "fields": {
                    "fully_sent_by_october_31": 4251,
                    "not_fully_sent_at_dec_1_noon_utc": 37,
                },
            },
            {
                "name": "order_date_by_created_at_and_unscanned_confirmed_labels_unsent",
                "reason": (
                    "Combined reading: orders dated by orders.created_at (#M762UTA3MZ, #9JA89FG9DB, #9MBD8SQ98K, "
                    "#U6JPKNJB2F) together with uncollected UPS CONFIRMED labels without replacement notes "
                    "(QS83082, QS84023) treated as unsent."
                ),
                "fields": {
                    "taken_within_2_business_days": 3137,
                    "fully_sent_by_october_31": 4252,
                    "not_fully_sent_at_dec_1_noon_utc": 37,
                },
            },
        ],
    },
    "r26": {
        "readings": [
            {
                "name": "shop_cash_counted_as_credit",
                "reason": (
                    "Order #345177968's split refund returned $30.00 to shop_cash (against checkout Shop Cash capture "
                    "T0000865) and $210.73 to shopify_payments; because the prompt does not state how to classify "
                    "Shop Cash, grouping shop_cash under store/platform credit moves $30.00 from "
                    "to_original_payment_method to as_store_credit_or_gift_card."
                ),
                "fields": {
                    "to_original_payment_method": 20843.35,
                    "as_store_credit_or_gift_card": 30.0,
                },
            },
            {
                "name": "shop_cash_excluded_as_non_money",
                "reason": (
                    "Treating Shop Cash as non-money platform promotional credit (matching r106's explicit rule that "
                    "Shop Cash spent or refunded is not money) excludes #345177968's $30.00 shop_cash refund leg from "
                    "money_back_total, to_original_payment_method, and for_products_returned_or_never_sent together "
                    "(orders_with_money_back stays 195 via its $210.73 card leg)."
                ),
                "fields": {
                    "money_back_total": 20843.35,
                    "to_original_payment_method": 20843.35,
                    "as_store_credit_or_gift_card": 0.0,
                    "for_products_returned_or_never_sent": 18938.89,
                },
            },
        ],
    },
}


def sanitize_reason_text(text: str) -> str:
    """Keep human-readable adjudication rationale while stripping any internal file references."""
    text = re.sub(r"\s*\([^)]*(?:\.md|\.py|\.json|/)[^)]*\)", "", text)
    return " ".join(text.split()).strip()


def clean_answer_key(raw_key: dict, orig_id: str = "") -> dict:
    """Build self-documenting tests/answer_key.json with tolerances and adjudicated joint readings."""
    adj = HARBOR_KEY_ADJUDICATIONS.get(orig_id, {})
    field_notes = adj.get("field_notes", {})
    cleaned_fields = []
    for f in raw_key["fields"]:
        entry = {"name": f["name"], "type": f["type"], "truth": f["truth"]}
        for k in ("tol", "tolerance", "value_type"):
            if k in f:
                entry[k] = f[k]
        if f.get("also_accept"):
            entry["also_accept"] = f["also_accept"]
            if f.get("also_accept_reason"):
                entry["also_accept_reason"] = sanitize_reason_text(str(f["also_accept_reason"]))
        if f["name"] in field_notes:
            entry["tol_reason"] = field_notes[f["name"]]
        elif f.get("tol_reason"):
            entry["tol_reason"] = sanitize_reason_text(str(f["tol_reason"]))
        cleaned_fields.append(entry)
    out: dict = {"fields": cleaned_fields}
    if "readings" in adj:
        out["readings"] = adj["readings"]
    elif raw_key.get("readings"):
        out["readings"] = [
            {
                "name": r.get("name", f"reading_{i+1}"),
                **({"reason": sanitize_reason_text(str(r["reason"]))} if r.get("reason") else {}),
                "fields": r["fields"],
            }
            for i, r in enumerate(raw_key["readings"])
        ]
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
    clean_key = clean_answer_key(raw_key, orig_id=orig_id)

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
        "readings": clean_key.get("readings", []),
        "question_excerpt": q_text[:420] + ("..." if len(q_text) > 420 else ""),
        "privacy": privacy,
    }


def write_showcase_markdown(records: list[dict], out_path: pathlib.Path):
    lines = [
        "# SellerBench v1 — Hard Frontier-Failure Samples (Harbor Dataset)",
        "",
        '<p align="center">',
        '  <img src="figures/sellerbench_banner.jpg" width="100%" alt="SellerBench v1">',
        "</p>",
        "",
        '<p align="center">',
        '  <img src="figures/hard_tasks.png" width="48%" alt="Hardened split heatmap across frontier models">',
        '  <img src="figures/real_records_vs_reality.png" width="50%" alt="Real store record discrepancies">',
        "</p>",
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
        if r.get("readings"):
            lines.append("**Accepted Joint Readings (`tests/answer_key.json`):**")
            for rd in r["readings"]:
                moved_str = ", ".join(f"`{k}={v}`" for k, v in rd["fields"].items())
                lines.append(f"- `{rd['name']}` ({moved_str}): {rd.get('reason', '')}")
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
