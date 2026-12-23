#!/usr/bin/env python3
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
    for old, new in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-"), ("\xa0", " ")):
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
    (out_dir / "reward.json").write_text(json.dumps(rewards, indent=2) + "\n")
    (out_dir / "grade_detail.json").write_text(json.dumps(res, indent=2, default=str) + "\n")

    via_note = f" (via reading={res['reading']!r})" if res.get("reading") else ""
    mix_note = f" [MIXED READINGS: {res['mixed_readings']}]" if res.get("mixed_readings") else ""
    print(f"SellerBench Verifier: passed={res['passed']}{via_note}{mix_note} | fields={res['right']}/{res['of']} ({res['score']*100:.1f}%)")
    for d in res["detail"]:
        mark = "PASS" if d["ok"] else "FAIL"
        via_fld = f" (matched {d['matched_via']!r})" if d.get("matched_via") else ""
        print(f"  [{mark}] {d['field']}: got={d['got']!r} | truth={d['truth']!r}{via_fld}")


if __name__ == "__main__":
    main()
