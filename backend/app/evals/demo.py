import json
import sys

from app.evals.runner import load_cases, score_case


def main() -> None:
    target = sys.argv[1] if len(sys.argv) > 1 else "checkout"
    cases = load_cases()
    selected = next((case for case in cases if target in case["repo"] or target in case["task_name"]), cases[0])
    result = score_case(selected)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
