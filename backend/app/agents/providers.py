import json
import time
from typing import Any

from openai import OpenAI

from app.core.config import get_settings


class AIProvider:
    def structured(self, purpose: str, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    def generate_patch(self, payload: dict[str, Any]) -> str | None:
        """Return a unified diff that fixes the issue, or None if this provider
        has no code model. Subclasses that can synthesize code override this."""
        return None

    def repair_patch(self, payload: dict[str, Any], failure_output: str) -> str | None:
        """Return a follow-up unified diff given failing test output, or None."""
        return None


class MockProvider(AIProvider):
    def structured(self, purpose: str, payload: dict[str, Any]) -> dict[str, Any]:
        settings = get_settings()
        time.sleep(settings.mock_ai_latency_ms / 1000)
        title = payload.get("title", "")
        if purpose == "relevance":
            repo = payload.get("repo", "")
            if "checkout" in repo:
                return {"selected_files": ["src/checkout.ts", "src/checkout.test.ts"], "reason": "Checkout calculation owns totals and tests.", "confidence": 0.95, "read_more_files": []}
            if "fastapi" in repo:
                return {"selected_files": ["app/main.py", "tests/test_todos.py"], "reason": "Todo routes and tests are relevant.", "confidence": 0.9, "read_more_files": []}
            if "pipeline" in repo:
                return {"selected_files": ["pipeline.py", "tests/test_pipeline.py"], "reason": "CSV parsing code and tests are relevant.", "confidence": 0.9, "read_more_files": []}
            return {"selected_files": ["src/Dashboard.tsx", "src/Dashboard.test.tsx"], "reason": "Dashboard chart behavior and tests are relevant.", "confidence": 0.88, "read_more_files": []}
        if purpose == "plan":
            return {"root_cause": f"Behavior described by '{title}' is implemented in selected files.", "steps": ["Add a focused regression test", "Make the smallest implementation change", "Run targeted and full tests"], "risk": "low", "rollback": "Revert the generated patch"}
        if purpose == "review":
            return {"recommendation": "needs human review", "confidence": 0.84, "review": "Patch is targeted, test-backed, and should be reviewed for domain assumptions before approval."}
        return {"summary": f"Mock response for {purpose}"}


class OpenAIProvider(AIProvider):
    def __init__(self) -> None:
        settings = get_settings()
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required when AI_PROVIDER=openai")
        self.client = OpenAI(api_key=settings.openai_api_key)

    def structured(self, purpose: str, payload: dict[str, Any]) -> dict[str, Any]:
        settings = get_settings()
        model = settings.openai_reasoning_model if purpose in {"plan", "patch", "repair"} else settings.openai_small_model
        if purpose == "review":
            model = settings.openai_review_model
        request: dict[str, Any] = {
            "model": model,
            "input": (
                "Return compact JSON only. Do not include chain-of-thought. "
                f"Purpose: {purpose}. Payload: {json.dumps(payload)[: settings.max_context_chars]}"
            ),
            "max_output_tokens": settings.openai_max_output_tokens,
        }
        if not model.startswith("gpt-5"):
            request["temperature"] = settings.openai_temperature
        response = self.client.responses.create(**request)
        text = response.output_text.strip()
        return json.loads(text)

    def _diff(self, instruction: str, payload: dict[str, Any]) -> str | None:
        settings = get_settings()
        request: dict[str, Any] = {
            "model": settings.openai_reasoning_model,
            "input": (
                f"{instruction} Return ONLY a valid unified git diff (no prose, no code "
                f"fences). Keep the change minimal and add or update a regression test. "
                f"Context: {json.dumps(payload)[: settings.max_context_chars]}"
            ),
            "max_output_tokens": settings.openai_max_output_tokens,
        }
        if not settings.openai_reasoning_model.startswith("gpt-5"):
            request["temperature"] = settings.openai_temperature
        text = self.client.responses.create(**request).output_text.strip()
        if text.startswith("```"):
            text = text.strip("`")
            text = text[text.find("diff ") :] if "diff " in text else text
        return text or None

    def generate_patch(self, payload: dict[str, Any]) -> str | None:
        return self._diff(
            "You are a senior engineer. Produce a patch that fixes the described issue.",
            payload,
        )

    def repair_patch(self, payload: dict[str, Any], failure_output: str) -> str | None:
        return self._diff(
            "Your previous patch did not make the tests pass. Given the failing test "
            f"output, produce a corrected patch. Failing output:\n{failure_output[:4000]}",
            payload,
        )


def get_ai_provider(force_mock: bool = False) -> AIProvider:
    settings = get_settings()
    if force_mock or settings.ai_provider == "mock":
        return MockProvider()
    return OpenAIProvider()
