from hashlib import sha256
from pathlib import Path
from typing import Any

SKIP_DIRS = {".git", "node_modules", ".next", ".venv", "__pycache__", ".pytest_cache"}


def detect_commands(path: Path) -> dict[str, Any]:
    package_json = path / "package.json"
    pyproject = path / "pyproject.toml"
    if package_json.exists():
        framework = "nextjs" if (path / "app").exists() else "react"
        return {
            "language": "typescript",
            "framework": framework,
            "test_command": "npm test",
            "build_command": "npm run build",
            "lint_command": "npm run typecheck",
            "security_commands": ["npm audit"],
        }
    if pyproject.exists() or (path / "requirements.txt").exists():
        framework = "fastapi" if (path / "app").exists() else "python"
        return {
            "language": "python",
            "framework": framework,
            "test_command": "python -m pytest",
            "build_command": "",
            "lint_command": "ruff check .",
            "security_commands": ["bandit -q -r ."],
        }
    return {"language": "unknown", "framework": "unknown", "test_command": "git status", "build_command": "", "lint_command": "", "security_commands": []}


def iter_files(path: Path) -> list[Path]:
    files: list[Path] = []
    for item in path.rglob("*"):
        if any(part in SKIP_DIRS for part in item.parts):
            continue
        if item.is_file():
            files.append(item)
    return files


def scan_repository(path: Path) -> dict[str, Any]:
    path = path.resolve()
    commands = detect_commands(path)
    files = iter_files(path)
    return {
        **commands,
        "file_count": len(files),
        "tree": build_tree(path),
        "snapshots": [
            {
                "file_path": str(file.relative_to(path)).replace("\\", "/"),
                "content_hash": sha256(file.read_bytes()).hexdigest(),
                "size_bytes": file.stat().st_size,
                "language": language_for(file),
            }
            for file in files
            if file.stat().st_size < 500_000
        ],
    }


def build_tree(path: Path) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = []
    for item in sorted(path.rglob("*")):
        if any(part in SKIP_DIRS for part in item.relative_to(path).parts):
            continue
        rel = str(item.relative_to(path)).replace("\\", "/")
        nodes.append({"path": rel, "type": "directory" if item.is_dir() else "file", "size": item.stat().st_size if item.is_file() else 0})
    return nodes


def language_for(file: Path) -> str:
    return {".py": "python", ".ts": "typescript", ".tsx": "typescript", ".js": "javascript", ".csv": "csv"}.get(file.suffix, "text")


def safe_file_content(repo_path: Path, requested: str) -> str:
    target = (repo_path / requested).resolve()
    if repo_path.resolve() not in target.parents and target != repo_path.resolve():
        raise ValueError("Path traversal blocked")
    if target.name in {".env", ".env.local"}:
        raise ValueError("Secret file access blocked")
    return target.read_text(encoding="utf-8")
