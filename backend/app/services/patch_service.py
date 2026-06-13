import re
import subprocess
from pathlib import Path

from app.core.config import get_settings

FORBIDDEN_FILES = {".env", ".env.local", "id_rsa", "id_ed25519"}


def changed_files(diff_text: str) -> list[str]:
    files: list[str] = []
    for match in re.finditer(r"^\+\+\+ b/(.+)$", diff_text, re.MULTILINE):
        files.append(match.group(1).strip())
    return files


def validate_patch(repo_path: Path, diff_text: str) -> dict:
    settings = get_settings()
    lines = diff_text.splitlines()
    if len(lines) > settings.max_patch_lines:
        raise ValueError("Patch exceeds maximum line count")
    files = changed_files(diff_text)
    if not files:
        raise ValueError("Patch does not include changed files")
    for file in files:
        target = (repo_path / file).resolve()
        if repo_path.resolve() not in target.parents:
            raise ValueError("Out-of-repo patch path blocked")
        if Path(file).name in FORBIDDEN_FILES:
            raise ValueError("Secret file patch blocked")
        if file.endswith(("package-lock.json", "pnpm-lock.yaml", "poetry.lock")):
            raise ValueError("Lockfile changes require explicit approval")
    return {"files_changed": files, "lines_added": sum(1 for line in lines if line.startswith("+") and not line.startswith("+++")), "lines_removed": sum(1 for line in lines if line.startswith("-") and not line.startswith("---"))}


def apply_patch(repo_path: Path, diff_text: str) -> None:
    validate_patch(repo_path, diff_text)
    proc = subprocess.run(["git", "apply", "--whitespace=fix", "-"], input=diff_text, text=True, cwd=repo_path, capture_output=True, check=False)
    if proc.returncode != 0:
        raise ValueError(proc.stderr)
