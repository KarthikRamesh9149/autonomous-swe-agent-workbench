import os
import re
import shlex
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from app.core.config import get_settings

ALLOWED_PREFIXES = [
    ["pytest"], ["python", "-m", "pytest"], ["npm", "test"], ["npm", "run", "test"],
    ["npm", "run", "build"], ["npm", "run", "lint"], ["npm", "run", "typecheck"],
    ["vitest"], ["jest"], ["playwright", "test"], ["ruff", "check"], ["mypy"],
    ["bandit"], ["semgrep"], ["npm", "audit"], ["git", "diff"], ["git", "status"], ["rg"],
]
BLOCK_PATTERNS = [
    r"\brm\s+-rf\b", r"\bcurl\b", r"\bwget\b", r"\bssh\b", r"\bscp\b", r"\bsudo\b",
    r"\bchmod\b", r"\bchown\b", r"\bdocker\s+run\b", r"\bpip\s+install\b", r"\bnpm\s+install\b",
    r"\bcat\s+\.env\b", r"\bprintenv\b", r"(^|\s)env(\s|$)", r"\bexport\b", r"[;&|`$<>]",
]
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"gh[opsu]_[A-Za-z0-9_]{20,}"),
    re.compile(r"(?i)(api[_-]?key|secret|token)=\S+"),
]


@dataclass
class CommandResult:
    command: str
    status: str
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: int
    blocked_reason: str = ""


def validate_command(command: str) -> list[str]:
    for pattern in BLOCK_PATTERNS:
        if re.search(pattern, command):
            raise ValueError(f"Blocked unsafe command pattern: {pattern}")
    args = shlex.split(command, posix=os.name != "nt")
    if not args:
        raise ValueError("Empty command")
    if not any(args[: len(prefix)] == prefix for prefix in ALLOWED_PREFIXES):
        raise ValueError("Command is not in the sandbox allowlist")
    return args


def redact(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    return redacted


def run_command(repo_path: Path, command: str, dry_run: bool = False) -> CommandResult:
    settings = get_settings()
    repo_path = repo_path.resolve()
    args = validate_command(command)
    if dry_run:
        return CommandResult(command=command, status="validated", exit_code=0, stdout="", stderr="", duration_ms=0)
    start = time.perf_counter()
    try:
        proc = subprocess.run(
            args,
            cwd=repo_path,
            shell=False,
            capture_output=True,
            text=True,
            timeout=settings.sandbox_timeout_seconds,
            env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": os.environ.get("PYTHONPATH", "")},
            check=False,
        )
        duration = int((time.perf_counter() - start) * 1000)
        max_bytes = settings.sandbox_max_output_bytes
        stdout = redact(proc.stdout[:max_bytes])
        stderr = redact(proc.stderr[:max_bytes])
        return CommandResult(command=command, status="passed" if proc.returncode == 0 else "failed", exit_code=proc.returncode, stdout=stdout, stderr=stderr, duration_ms=duration)
    except subprocess.TimeoutExpired as exc:
        duration = int((time.perf_counter() - start) * 1000)
        timeout_stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return CommandResult(
            command=command,
            status="timeout",
            exit_code=124,
            stdout=redact(timeout_stdout[: settings.sandbox_max_output_bytes]),
            stderr="Command timed out",
            duration_ms=duration,
        )
