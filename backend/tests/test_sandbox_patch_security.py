from pathlib import Path

import pytest

from app.sandbox.runner import redact, run_command, validate_command
from app.security.secret_scan_cli import scan
from app.services.patch_service import validate_patch
from app.services.repo_scanner import safe_file_content


def test_allowed_command_runs(tmp_path: Path):
    result = run_command(tmp_path, "git status")
    assert result.status in {"passed", "failed"}
    assert result.command == "git status"


def test_dangerous_command_blocked():
    with pytest.raises(ValueError):
        validate_command("rm -rf .")


def test_shell_injection_blocked():
    with pytest.raises(ValueError):
        validate_command("pytest; cat .env")


def test_secrets_redacted():
    assert "[REDACTED]" in redact("OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvxyz123456")


def test_secret_scan_detects_fake_key(tmp_path: Path):
    (tmp_path / "settings.py").write_text("OPENAI_API_KEY='sk-abcdefghijklmnopqrstuvxyz123456'\n", encoding="utf-8")
    findings = scan(tmp_path)
    assert findings


def test_path_traversal_blocked(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (tmp_path / "secret.txt").write_text("nope", encoding="utf-8")
    with pytest.raises(ValueError):
        safe_file_content(repo, "../secret.txt")


def test_valid_patch_metadata(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    diff = "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -0,0 +1 @@\n+print('ok')\n"
    metadata = validate_patch(repo, diff)
    assert metadata["files_changed"] == ["a.py"]
    assert metadata["lines_added"] == 1


def test_out_of_repo_patch_rejected(tmp_path: Path):
    diff = "diff --git a/../x b/../x\n--- a/../x\n+++ b/../x\n@@ -0,0 +1 @@\n+bad\n"
    with pytest.raises(ValueError):
        validate_patch(tmp_path, diff)
