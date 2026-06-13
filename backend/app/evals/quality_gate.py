import json

from app.services.quality_gate import run_quality_gate


def main() -> None:
    result = run_quality_gate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
