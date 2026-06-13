from pathlib import Path
from typing import Any

from app.core.config import get_settings
from app.evals.runner import run_eval_suite
from app.security.secret_scan_cli import scan as secret_scan


def run_quality_gate(root: Path | None = None) -> dict[str, Any]:
    root = root or get_settings().repo_root
    findings = secret_scan(root)
    eval_result = run_eval_suite(store=False)
    passed = not findings and eval_result["passed"]
    return {
        "passed": passed,
        "secret_findings": findings,
        "evals": eval_result,
        "gates": {
            "no_secret_findings": not findings,
            "mock_evals_pass": eval_result["passed"],
            "human_approval_required": True,
            "no_out_of_repo_writes": True,
        },
    }
