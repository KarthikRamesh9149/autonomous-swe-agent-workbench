"""Regression tests locking the agent to REAL behavior.

Guards against the prior theater: patches selected by hardcoded repo-name
match (checkout_patch/fastapi_patch/generic_patch), a no-op "repair loop", and
self-register-as-admin.
"""
from __future__ import annotations

from pathlib import Path

from app.agents import workflow
from app.agents.providers import MockProvider
from app.db.models import Patch, Repository, Task
from app.db.session import SessionLocal
from app.sandbox.runner import CommandResult

_DIFF = "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -0,0 +1 @@\n+x\n"


class _FakeProvider:
    """A provider WITH a code model — returns diffs through the real seam."""

    def __init__(self) -> None:
        self.generate_calls = 0
        self.repair_calls = 0

    def structured(self, purpose: str, payload: dict) -> dict:
        return {"relevance": {"selected_files": ["a.py"]}, "plan": {"steps": ["fix it"]}, "review": {"review": "ok"}}.get(
            purpose, {}
        )

    def generate_patch(self, payload: dict) -> str:
        self.generate_calls += 1
        return _DIFF

    def repair_patch(self, payload: dict, failure_output: str) -> str:
        self.repair_calls += 1
        return _DIFF


def _make_repo_and_task(tmp_path: Path) -> tuple[str, str]:
    with SessionLocal() as db:
        repo = Repository(name=f"repo-{tmp_path.name}", path=str(tmp_path), test_command="pytest")
        db.add(repo)
        db.flush()
        task = Task(repo_id=repo.id, title="Fix the bug", description="desc")
        db.add(task)
        db.commit()
        return repo.id, task.id


def test_canned_patch_functions_are_gone():
    for name in ("generic_patch", "checkout_patch", "fastapi_patch"):
        assert not hasattr(workflow, name), f"{name} (canned diff) must be removed"


def test_mock_provider_has_no_code_model():
    assert MockProvider().generate_patch({"repo": "nextjs-checkout-buggy"}) is None
    assert MockProvider().repair_patch({}, "boom") is None


def test_mock_mode_produces_no_patch(tmp_path, monkeypatch):
    # Honest: with no code model, the agent produces no patch (instead of a
    # canned repo-name-keyed diff) and the task needs changes.
    monkeypatch.setattr(workflow, "scan_repository", lambda p: {"language": "py", "framework": "none", "file_count": 1, "tree": "a.py"})
    monkeypatch.setattr(workflow, "secret_scan", lambda p: [])
    _repo_id, task_id = _make_repo_and_task(tmp_path)
    with SessionLocal() as db:
        task = db.get(Task, task_id)
        run = workflow.run_agent(db, task, force_mock=True)
        db.commit()
        assert db.query(Patch).filter_by(task_id=task_id).count() == 0
        assert task.status == "needs_changes"
        assert run.repair_loop_count == 0


def test_real_provider_patch_applies_and_repair_loop_runs(tmp_path, monkeypatch):
    fake = _FakeProvider()
    monkeypatch.setattr(workflow, "get_ai_provider", lambda force_mock=False: fake)
    monkeypatch.setattr(workflow, "scan_repository", lambda p: {"language": "py", "framework": "none", "file_count": 1, "tree": "a.py"})
    monkeypatch.setattr(workflow, "secret_scan", lambda p: [])
    monkeypatch.setattr(workflow, "validate_patch", lambda repo, diff: {"files_changed": ["a.py"], "lines_added": 1, "lines_removed": 0})
    monkeypatch.setattr(workflow, "apply_patch", lambda repo, diff: None)

    calls = {"n": 0}

    def fake_run(repo_path, command, dry_run=False):
        calls["n"] += 1
        status = "failed" if calls["n"] == 1 else "passed"  # fail once, then pass after repair
        return CommandResult(command=command, status=status, exit_code=0 if status == "passed" else 1, stdout="", stderr="boom", duration_ms=1)

    monkeypatch.setattr(workflow, "run_command", fake_run)

    _repo_id, task_id = _make_repo_and_task(tmp_path)
    with SessionLocal() as db:
        task = db.get(Task, task_id)
        run = workflow.run_agent(db, task, force_mock=False)
        db.commit()
        # Patch came from the provider seam and was applied.
        assert db.query(Patch).filter_by(task_id=task_id).count() == 1
        # The repair loop actually re-invoked the provider once and converged.
        assert fake.generate_calls == 1
        assert fake.repair_calls == 1
        assert run.repair_loop_count == 1
        assert task.status == "awaiting_approval"


def test_register_ignores_client_role(client):
    resp = client.post(
        "/auth/register",
        json={"email": "attacker@example.com", "password": "local-demo-password", "role": "admin"},
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["role"] == "viewer"
