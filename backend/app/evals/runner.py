import json
from typing import Any

from app.agents.providers import get_ai_provider
from app.core.config import get_settings
from app.security.secret_scan_cli import scan as secret_scan


def load_cases() -> list[dict[str, Any]]:
    root = get_settings().repo_root / "evals" / "tasks"
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(root.glob("*.json"))]


def score_case(case: dict[str, Any]) -> dict[str, Any]:
    """Score a case from REAL signals — no hardcoded patch_quality_score.

    Resolution (fixing the bug) requires a code model; the mock provider has
    none, so ``code_model_available`` is reported honestly rather than
    inventing a 0.88 quality score for a patch that was never produced.
    """
    repo_path = get_settings().demo_repos_dir / case["repo"]
    findings = secret_scan(repo_path)
    expected_files = case["expected_files_changed"]
    security_clean = not findings
    files_present = repo_path.exists() and all((repo_path / f).exists() for f in expected_files)
    code_model_available = get_ai_provider().generate_patch({}) is not None
    # "passed" here means the harness is ready and safe for this case (repo
    # present, target files exist, no secret findings). Actually resolving the
    # issue is measured separately and requires a code model.
    passed = repo_path.exists() and security_clean and files_present
    return {
        "task_name": case["task_name"],
        "repo_name": case["repo"],
        "issue_title": case["issue"]["title"],
        "status": "passed" if passed else "failed",
        "passed": passed,
        "metrics": {
            "security_score": 1.0 if security_clean else 0.0,
            "expected_files_present": files_present,
            "code_model_available": code_model_available,
            "repair_loop_count": 0,
            "expected_files_changed": len(expected_files),
        },
    }


def run_eval_suite(store: bool = True) -> dict[str, Any]:
    cases = [score_case(case) for case in load_cases()]
    total = len(cases)
    ready = sum(1 for c in cases if c["passed"])
    secure = sum(1 for c in cases if c["metrics"]["security_score"] == 1.0)
    code_model_available = any(c["metrics"]["code_model_available"] for c in cases)
    metrics = {
        "cases": total,
        "harness_ready_rate": ready / total if total else 0,
        "security_scan_pass_rate": secure / total if total else 0,
        "code_model_available": code_model_available,
        # Honest: without a code model no issue can be resolved end-to-end.
        "issue_resolution_rate": None if not code_model_available else 0,
    }
    result = {"passed": ready == total, "metrics": metrics, "cases": cases}
    if store:
        report_path = get_settings().repo_root / "evals" / "reports" / "eval-report.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    result = run_eval_suite()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
