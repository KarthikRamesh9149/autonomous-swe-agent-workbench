# Autonomous SWE Agent Workbench

Controlled OpenAI-powered autonomous software-engineering agent workbench with sandboxing, tests, repair loops, security scans, evals, and human approval.

This repository is local-first. Local demos are designed to use OpenAI when `OPENAI_API_KEY` is set. Tests, CI, and offline demos use deterministic mock mode so no cloud secret is required.

## Problem

Autonomous coding agents need more than a prompt box. They need repository inspection, bounded command execution, traceable decisions, test-backed patches, repair loops, security checks, and a human approval gate.

## What It Does

- Imports local demo repositories.
- Accepts GitHub-style tasks.
- Runs a controlled agent workflow: scan, rank files, plan, test, patch, repair, scan, summarize, review.
- Executes only allowlisted commands inside the selected repository.
- Stores task events, agent steps, tests, patches, security runs, eval cases, and audit logs.
- Provides a Next.js dashboard for traces, diffs, tests, security, evals, and reviews.

## Architecture

```mermaid
flowchart LR
  UI[Next.js UI] --> API[FastAPI API]
  API --> DB[(PostgreSQL)]
  API --> Agent[Agent Workflow]
  Agent --> AI[OpenAI or Mock Provider]
  Agent --> Sandbox[Allowlisted Sandbox Runner]
  Sandbox --> Repo[Local Demo Repository]
  Agent --> Security[Secret and Security Scanner]
  Agent --> Review[Human Approval Gate]
```

## Agent Workflow

```mermaid
flowchart TD
  Issue --> Scan --> Rank --> Reproduce --> TestWriter --> Plan --> Patch --> Apply --> Tests --> Repair
  Repair --> Security --> Summary --> Review --> Approval
```

## Local Setup

1. Copy `.env.example` to `.env`.
2. Add `OPENAI_API_KEY` for real local OpenAI runs.
3. Run `make up`.
4. In another shell run `make migrate` and `make seed`.
5. Open `http://localhost:3000`.

Seeded users use `local-demo-password`:
- `admin@example.com`
- `engineer@example.com`
- `reviewer@example.com`
- `viewer@example.com`

## Commands

- `make up`: start frontend, backend, Postgres, and Redis.
- `make migrate`: run Alembic migrations.
- `make seed`: seed users and demo repositories.
- `make demo-agent-checkout`: run mock checkout demo verification.
- `make backend-test`: run backend tests.
- `make frontend-typecheck`: run TypeScript checks.
- `make evals`: run local mock evals.
- `make quality-gate`: run secret scan and eval gates.
- `make verify`: run the full local verification suite.

## OpenAI Mode

Set `AI_PROVIDER=openai` and `OPENAI_API_KEY` in `.env`. The backend routes classification and review work through the configured OpenAI models. Tests and CI force mock mode.

## Sandbox Model

The sandbox accepts command arrays parsed from an allowlist, blocks shell chaining and sensitive command families, runs in the selected repository directory, enforces timeouts, truncates output, redacts common secret patterns, and records audit/task events.

## Limitations

This is a local-first engineering workbench, not a hardened multi-tenant isolation boundary. It does not auto-merge, create real PRs, deploy cloud infrastructure, or run arbitrary shell commands.

See:
- [Architecture](docs/architecture.md)
- [Agent workflow](docs/agent-workflow.md)
- [Sandboxing](docs/sandboxing.md)
- [Security](docs/security.md)
- [OpenAI](docs/openai.md)
- [Evals](docs/evals.md)
- [Local development](docs/local-development.md)
- [Docker Compose](docs/docker-compose.md)
- [Demo script](docs/demo-script.md)
- [World-class checklist](docs/world-class-repo-checklist.md)
- [GitHub publishing](docs/github-publishing.md)
