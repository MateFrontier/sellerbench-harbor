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
    assert r1["material_money_error"] == 0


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
