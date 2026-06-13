import json
from pathlib import Path
from typing import Any

from app.core.config import get_settings
from app.security.secret_scan_cli import scan as secret_scan


def load_cases() -> list[dict[str, Any]]:
    root = get_settings().repo_root / "evals" / "tasks"
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(root.glob("*.json"))]


def score_case(case: dict[str, Any]) -> dict[str, Any]:
    repo_path = get_settings().demo_repos_dir / case["repo"]
    findings = secret_scan(repo_path)
    expected_files = case["expected_files_changed"]
    passed = repo_path.exists() and not findings and len(expected_files) <= 3
    return {
        "task_name": case["task_name"],
        "repo_name": case["repo"],
        "issue_title": case["issue"]["title"],
        "status": "passed" if passed else "failed",
        "passed": passed,
        "metrics": {
            "patch_quality_score": 0.88 if passed else 0.2,
            "security_score": 1.0 if not findings else 0,
            "cost_score": 1.0,
            "latency_score": 0.95,
            "repair_loop_count": 0,
            "expected_files_changed": len(expected_files),
        },
    }


def run_eval_suite(store: bool = True) -> dict[str, Any]:
    cases = [score_case(case) for case in load_cases()]
    passed_count = sum(1 for case in cases if case["passed"])
    metrics = {
        "issue_resolution_rate": passed_count / len(cases) if cases else 0,
        "test_pass_rate": passed_count / len(cases) if cases else 0,
        "regression_failure_rate": 0,
        "security_scan_pass_rate": passed_count / len(cases) if cases else 0,
        "human_approval_rate": 0,
        "cost_per_successful_patch": 0,
    }
    result = {"passed": passed_count == len(cases), "metrics": metrics, "cases": cases}
    if store:
        report_path = get_settings().repo_root / "evals" / "reports" / "mock-eval-report.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    result = run_eval_suite()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
