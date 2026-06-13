import json
import re
import sys
from pathlib import Path

PATTERNS = {
    "openai_key": re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    "github_token": re.compile(r"gh[opsu]_[A-Za-z0-9_]{20,}"),
    "generic_secret": re.compile(r"(?i)(password|secret|api[_-]?key)\s*=\s*['\"]?[A-Za-z0-9_\-]{16,}"),
}
SKIP = {".git", "node_modules", ".next", "__pycache__", ".pytest_cache", ".venv"}
SKIP_FILES = {".env", ".env.local"}


def scan(root: Path) -> list[dict]:
    findings: list[dict] = []
    for file in root.rglob("*"):
        if any(part in SKIP for part in file.parts) or file.name in SKIP_FILES or not file.is_file() or file.stat().st_size > 500_000:
            continue
        try:
            text = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            if "pragma: allowlist secret" in line or "local-demo-password" in line:
                continue
            for name, pattern in PATTERNS.items():
                if pattern.search(line):
                    findings.append({"file": str(file.relative_to(root)), "line": line_no, "type": name, "severity": "critical"})
    return findings


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    findings = scan(root)
    print(json.dumps({"findings": findings, "count": len(findings)}, indent=2))
    raise SystemExit(1 if findings else 0)


if __name__ == "__main__":
    main()
