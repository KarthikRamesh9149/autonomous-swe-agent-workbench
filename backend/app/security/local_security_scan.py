import json
import sys
from pathlib import Path

from app.security.secret_scan_cli import scan


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    findings = scan(root)
    report = {
        "status": "failed" if findings else "passed",
        "critical": len(findings),
        "high": 0,
        "medium": 0,
        "low": 0,
        "findings": findings,
    }
    print(json.dumps(report, indent=2))
    raise SystemExit(1 if findings else 0)


if __name__ == "__main__":
    main()
