import json

from app.agents.providers import OpenAIProvider
from app.core.config import get_settings


def main() -> None:
    settings = get_settings()
    if not settings.enable_openai_smoke:
        print(json.dumps({"status": "skipped", "reason": "ENABLE_OPENAI_SMOKE is not enabled"}))
        return
    provider = OpenAIProvider()
    result = provider.structured(
        "relevance",
        {
            "title": "Checkout total is wrong when discount and tax are both applied.",
            "repo": "nextjs-checkout-buggy",
            "tree": [
                {"path": "src/checkout.ts", "type": "file"},
                {"path": "src/checkout.test.ts", "type": "file"},
            ],
        },
    )
    print(json.dumps({"status": "passed", "provider": "openai", "result": result}, indent=2))


if __name__ == "__main__":
    main()
