import json
from pathlib import Path

from app.evals.runner import run_eval_suite


def main() -> None:
    result = run_eval_suite(store=False)
    output = Path("evals/reports/demo-report.md")
    output.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Autonomous SWE Agent Workbench Demo Report",
        "",
        f"Pass rate: {result['metrics']['issue_resolution_rate']:.0%}",
        "",
        "```json",
        json.dumps(result, indent=2),
        "```",
    ]
    output.write_text("\n".join(lines), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
