"""End-to-end validation of SellerBench Harbor tasks: Harbor schema, CLI preflight, oracle solutions, and verifier rewards."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

import pytest
from harbor.models.task.task import Task

ROOT = pathlib.Path(__file__).resolve().parents[1]
TASKS_DIR = ROOT / "tasks"
TASK_DIRS = sorted(p for p in TASKS_DIR.iterdir() if p.is_dir()) if TASKS_DIR.exists() else []


def test_expected_18_hard_tasks_present():
    assert len(TASK_DIRS) == 18


@pytest.mark.parametrize("task_dir", TASK_DIRS, ids=lambda p: p.name)
def test_harbor_task_schema_and_structure(task_dir: pathlib.Path):
    task = Task(task_dir)
    assert task.config.schema_version == "1.4"
    assert task.config.task is not None
    assert task.config.task.name == f"matelabs/{task_dir.name}"
    assert (task_dir / "instruction.md").is_file()
    assert (task_dir / "environment" / "Dockerfile").is_file()
    assert any((task_dir / "environment" / "data").iterdir())
    assert (task_dir / "tests" / "test.sh").is_file()
    assert (task_dir / "tests" / "verify.py").is_file()
    assert (task_dir / "tests" / "answer_key.json").is_file()
    assert (task_dir / "solution" / "solve.sh").is_file()
    # Ensure answer_key is NEVER inside environment/
    env_files = {p.name for p in (task_dir / "environment").rglob("*")}
    assert "answer_key.json" not in env_files
    assert "solve.py" not in env_files


@pytest.mark.parametrize("task_dir", TASK_DIRS, ids=lambda p: p.name)
def test_oracle_solver_and_verifier_end_to_end(task_dir: pathlib.Path, tmp_path: pathlib.Path):
    """Simulate container execution: run oracle solve.py/oracle_answer -> verify.py -> assert reward == 1.0."""
    ans_out = tmp_path / "answer.json"
    ver_out = tmp_path / "verifier"
    data_dir = task_dir / "environment" / "data"
    sol_dir = task_dir / "solution"
    key_path = task_dir / "tests" / "answer_key.json"
    verify_py = task_dir / "tests" / "verify.py"

    # 1. Missing answer yields reward = 0.0
    subprocess.run(
        [sys.executable, str(verify_py), "--answer", str(ans_out), "--key", str(key_path), "--out-dir", str(ver_out)],
        check=True,
        capture_output=True,
    )
    r0 = json.loads((ver_out / "reward.json").read_text())
    assert r0["reward"] == 0.0
    assert r0["field_score"] == 0.0

    # 2. Run oracle solution against environment/data
    if (sol_dir / "solve.py").is_file():
        work = tmp_path / "oracle_work"
        (work / "key").mkdir(parents=True)
        (work / "pack").symlink_to(data_dir)
        (work / "key" / "solve.py").write_text((sol_dir / "solve.py").read_text())
        proc = subprocess.run([sys.executable, str(work / "key" / "solve.py")], cwd=str(work), check=True, capture_output=True, text=True)
        raw = json.loads(proc.stdout.strip())
        key = json.loads(key_path.read_text())
        expected = {f["name"] for f in key["fields"]}
        ans = raw["answer"] if isinstance(raw, dict) and "answer" in raw and isinstance(raw["answer"], dict) and expected <= set(raw["answer"].keys()) else raw
        ans_out.write_text(json.dumps(ans))
    else:
        ans_out.write_text((sol_dir / "oracle_answer.json").read_text())

    # 3. Verify oracle answer passes with reward == 1.0 and field_score == 1.0
    subprocess.run(
        [sys.executable, str(verify_py), "--answer", str(ans_out), "--key", str(key_path), "--out-dir", str(ver_out)],
        check=True,
        capture_output=True,
    )
    r1 = json.loads((ver_out / "reward.json").read_text())
    assert r1["reward"] == 1.0
    assert r1["field_score"] == 1.0
    assert r1["consistent_field_score"] == 1.0
    assert r1["material_money_error"] == 0

    # 4. Verify every adjudicated joint reading passes atomically, mixed readings fail, and --strict-primary rejects non-truth
    key_obj = json.loads(key_path.read_text())
    truth_map = {f["name"]: f["truth"] for f in key_obj["fields"]}
    tol_map = {f["name"]: f.get("tol", f.get("tolerance")) for f in key_obj["fields"]}
    type_map = {f["name"]: f["type"] for f in key_obj["fields"]}
    for rd in key_obj.get("readings") or []:
        assert rd.get("name") and rd.get("reason") and rd.get("fields")
        rd_ans = {**truth_map, **rd["fields"]}
        ans_out.write_text(json.dumps(rd_ans))
        subprocess.run(
            [sys.executable, str(verify_py), "--answer", str(ans_out), "--key", str(key_path), "--out-dir", str(ver_out)],
            check=True,
            capture_output=True,
        )
        r_rd = json.loads((ver_out / "reward.json").read_text())
        detail_rd = json.loads((ver_out / "grade_detail.json").read_text())
        assert r_rd["reward"] == 1.0
        assert r_rd["consistent_field_score"] == 1.0
        assert detail_rd.get("reading") == rd["name"]

        # --strict-primary must reject any reading that diverges from primary truth outside field tolerance
        diverges_from_truth = any(
            abs(float(rd["fields"][k]) - float(truth_map[k])) > (tol_map[k] if tol_map[k] is not None else (0.01 if type_map[k] in ("money", "percent") else 0)) + 1e-9
            for k in rd["fields"]
        )
        if diverges_from_truth:
            subprocess.run(
                [sys.executable, str(verify_py), "--strict-primary", "--answer", str(ans_out), "--key", str(key_path), "--out-dir", str(ver_out)],
                check=True,
                capture_output=True,
            )
            r_strict = json.loads((ver_out / "reward.json").read_text())
            assert r_strict["reward"] == 0.0

        # Mixing one moved field from a multi-field reading with primary truth on another moved field must fail
        moved_keys = [
            k for k in rd["fields"]
            if abs(float(rd["fields"][k]) - float(truth_map[k])) > (tol_map[k] if tol_map[k] is not None else (0.01 if type_map[k] in ("money", "percent") else 0)) + 1e-9
        ]
        if len(moved_keys) >= 2:
            mixed_ans = {**truth_map, moved_keys[0]: rd["fields"][moved_keys[0]]}
            # Only test if mixed_ans doesn't accidentally match some other complete reading
            other_match = any(
                all(mixed_ans[k] == o["fields"].get(k, truth_map[k]) for k in truth_map)
                for o in key_obj["readings"]
            )
            if not other_match:
                ans_out.write_text(json.dumps(mixed_ans))
                subprocess.run(
                    [sys.executable, str(verify_py), "--answer", str(ans_out), "--key", str(key_path), "--out-dir", str(ver_out)],
                    check=True,
                    capture_output=True,
                )
                r_mix = json.loads((ver_out / "reward.json").read_text())
                detail_mix = json.loads((ver_out / "grade_detail.json").read_text())
                assert r_mix["reward"] == 0.0
                assert r_mix["consistent_field_score"] < 1.0
                assert "mixed_readings" in detail_mix


def test_adjudicated_readings_match_executable_data_derivations(tmp_path: pathlib.Path):
    """Re-derive r31 (created_at), r26 (shop_cash), r08 (created_at), and h23 (created_at) directly from CSVs."""
    cases = [
        (
            "routine-r31-shipping-speed",
            'orders["placed"] = orders.processed_at.dt.tz_convert(TZ)',
            'orders["placed"] = orders.created_at.dt.tz_convert(TZ)',
            "order_date_by_created_at",
        ),
        (
            "routine-r26-refunds-scorecard",
            'STORE_CREDIT_GATEWAYS = {"gift_card", "shopify_store_credit", "store_credit"}',
            'STORE_CREDIT_GATEWAYS = {"gift_card", "shopify_store_credit", "store_credit", "shop_cash"}',
            "shop_cash_counted_as_credit",
        ),
        (
            "routine-r08-monthly-close",
            'october = [o for o in orders if in_october(o["processed_at"]) and not o["cancelled_at"] and o["test"] != "true"]',
            'october = [o for o in orders if in_october(o["created_at"]) and not o["cancelled_at"] and o["test"] != "true"]',
            "order_date_by_created_at",
        ),
        (
            "hard-h23-q3-international-fx-sales",
            'o["processed_at"]',
            'o["created_at"]',
            "order_date_by_created_at",
        ),
    ]
    for idx, (slug, old, new, expected_reading) in enumerate(cases):
        tdir = TASKS_DIR / slug
        code = (tdir / "solution" / "solve.py").read_text()
        assert old in code
        work = tmp_path / f"case_{idx}"
        (work / "key").mkdir(parents=True)
        (work / "pack").symlink_to(tdir / "environment" / "data")
        (work / "key" / "solve.py").write_text(code.replace(old, new))
        proc = subprocess.run([sys.executable, str(work / "key" / "solve.py")], cwd=str(work), check=True, capture_output=True, text=True)
        ans_path = work / "answer.json"
        ans_path.write_text(proc.stdout.strip())
        ver_out = work / "verifier"
        subprocess.run(
            [sys.executable, str(tdir / "tests" / "verify.py"), "--answer", str(ans_path), "--key", str(tdir / "tests" / "answer_key.json"), "--out-dir", str(ver_out)],
            check=True,
            capture_output=True,
        )
        rw = json.loads((ver_out / "reward.json").read_text())
        gd = json.loads((ver_out / "grade_detail.json").read_text())
        assert rw["reward"] == 1.0
        assert gd.get("reading") == expected_reading


def test_harbor_cli_config_resolution():
    harbor_bin = ROOT / ".venv" / "bin" / "harbor"
    proc = subprocess.run(
        [str(harbor_bin), "run", "-p", str(TASKS_DIR), "--agent", "oracle", "--print-config"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, f"harbor print-config failed:\n{proc.stdout}\n{proc.stderr}"
    cfg = json.loads(proc.stdout)
    assert cfg["datasets"][0]["path"].endswith("tasks")
