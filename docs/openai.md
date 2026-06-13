# OpenAI

The backend uses provider abstractions:
- `OpenAIProvider` for real local demos.
- `MockProvider` for deterministic tests, CI, and offline demos.

Set:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=...
OPENAI_SMALL_MODEL=gpt-5-nano
OPENAI_REASONING_MODEL=gpt-5
OPENAI_REVIEW_MODEL=gpt-5-mini
```

Structured outputs are requested as JSON. The app stores summaries, latency, token/cost placeholders, and artifacts without exposing chain-of-thought.

Run a local smoke check after adding a key:

```bash
make openai-smoke
```

The command prints the structured model response but never prints the API key.
