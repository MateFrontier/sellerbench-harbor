#!/usr/bin/env python3
"""SellerBench deterministic verifier for Harbor (exact parity with sellerbench/harness/grade.py)."""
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
    (out_dir / "reward.json").write_text(json.dumps(rewards, indent=2) + "\n")
    (out_dir / "grade_detail.json").write_text(json.dumps(res, indent=2, default=str) + "\n")

    print(f"SellerBench Verifier: passed={res['passed']} | fields={res['right']}/{res['of']} ({res['score']*100:.1f}%)")
    for d in res["detail"]:
        mark = "PASS" if d["ok"] else "FAIL"
        print(f"  [{mark}] {d['field']}: got={d['got']!r} | truth={d['truth']!r}")


if __name__ == "__main__":
    main()
