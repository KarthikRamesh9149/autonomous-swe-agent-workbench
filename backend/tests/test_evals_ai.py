import os

import pytest

from app.agents.providers import MockProvider, OpenAIProvider
from app.evals.runner import run_eval_suite


def test_mock_provider_deterministic():
    result = MockProvider().structured("relevance", {"repo": "nextjs-checkout-buggy", "title": "checkout bug"})
    assert result["selected_files"] == ["src/checkout.ts", "src/checkout.test.ts"]


def test_openai_provider_missing_key_graceful(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    from app.core.config import get_settings

    get_settings.cache_clear()
    with pytest.raises(RuntimeError):
        OpenAIProvider()
    get_settings.cache_clear()


def test_eval_suite_runs_in_mock_mode(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "mock")
    result = run_eval_suite(store=False)
    assert "metrics" in result
    assert len(result["cases"]) == 4
