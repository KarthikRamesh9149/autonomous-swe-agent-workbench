# Autonomous SWE Agent Workbench

Controlled OpenAI-powered autonomous software-engineering agent workbench with sandboxing, tests, repair loops, security scans, evals, and human approval.

![CI](https://github.com/KarthikRamesh9149/autonomous-swe-agent-workbench/actions/workflows/ci.yml/badge.svg)

![Autonomous SWE Agent Workbench dashboard](docs/assets/dashboard.png)

## What This Is

Autonomous SWE Agent Workbench is a local-first platform for running AI software-engineering agents inside a controlled engineering workflow. It takes a GitHub-style issue, inspects a local repository, selects relevant files, plans a fix, generates tests and a patch, runs commands through a sandbox allowlist, performs repair loops, scans for security issues, produces a PR summary and AI review, then waits for human approval.

This is not an “AI writes code” toy. The repository includes a real FastAPI backend, Next.js frontend, PostgreSQL/Redis local stack, runnable buggy demo repositories, deterministic evals, quality gates, CI, security documentation, and a tested OpenAI integration path.

## Why It Exists

Autonomous coding agents need guardrails. A useful SWE agent platform must answer:

- What repository and files did the agent inspect?
- What commands was it allowed to run?
- What tests were added or executed?
- Did the patch apply cleanly?
- Were secrets or critical security issues introduced?
- What did the agent decide at each step?
- Who approved or rejected the result?

This workbench makes those answers traceable.

## Core Capabilities

- JWT authentication with admin, engineer, reviewer, and viewer roles.
- Local repository import and file-tree/content APIs.
- Four runnable intentionally buggy demo repositories.
- Agent workflow with issue intake, scan, relevance ranking, test writing, planning, patching, repair, security, PR summary, code review, and approval gate.
- OpenAI provider for real local demos.
- Deterministic mock provider for tests, CI, and offline demos.
- Sandbox command runner with allowlisted command families, timeout handling, output limits, redaction, and blocked-command audit behavior.
- Patch validation for path traversal, secret files, lockfiles, oversized patches, and out-of-repo writes.
- Local secret scanning and security-run storage.
- Eval suite with golden demo cases and quality metrics.
- Next.js operator UI for dashboard, repositories, tasks, traces, diffs, tests, repair loops, security, review, evals, audit logs, and metrics.
- Docker Compose local stack.
- GitHub Actions CI that runs without OpenAI credentials.

## Architecture

```mermaid
flowchart LR
  UI["Next.js Operator UI"] --> API["FastAPI API"]
  API --> DB[("PostgreSQL")]
  API --> Redis[("Redis")]
  API --> Agent["Agent Orchestrator"]
  Agent --> AI["OpenAI Provider or Mock Provider"]
  Agent --> Sandbox["Sandbox Command Runner"]
  Sandbox --> Repo["Selected Local Repository"]
  Agent --> Patch["Patch Validator and Applier"]
  Agent --> Security["Secret and Security Scanner"]
  Agent --> Review["Human Approval Gate"]
```

## Agent Workflow

```mermaid
flowchart TD
  Issue["Issue Intake"] --> Scan["Repository Scan"]
  Scan --> Rank["File Relevance Ranking"]
  Rank --> Reproduce["Bug Reproducer"]
  Reproduce --> Tests["Test Writer"]
  Tests --> Plan["Implementation Planner"]
  Plan --> Patch["Patch Generator"]
  Patch --> Apply["Controlled Patch Apply"]
  Apply --> RunTests["Sandboxed Test Runner"]
  RunTests --> Repair["Bounded Repair Loop"]
  Repair --> Security["Security Scan"]
  Security --> Summary["PR Summary"]
  Summary --> Review["AI Code Review"]
  Review --> Approval["Human Approval Gate"]
```

## Quickstart

```bash
cp .env.example .env
# Add OPENAI_API_KEY to .env for real OpenAI local runs.
make up
make migrate
make seed
```

Open:

- Frontend: `http://localhost:3000`
- Backend health: `http://localhost:8000/health`

Seeded users use the local demo password `local-demo-password`:

- `admin@example.com`
- `engineer@example.com`
- `reviewer@example.com`
- `viewer@example.com`

## Port Overrides

If ports are already occupied, Docker Compose supports overrides:

```powershell
$env:FRONTEND_PORT="3002"
$env:BACKEND_PORT="8002"
$env:POSTGRES_PORT="55432"
$env:REDIS_PORT="56379"
$env:NEXT_PUBLIC_API_BASE_URL="http://localhost:8002"
docker compose up --build -d
```

## Common Commands

| Command | Purpose |
| --- | --- |
| `make up` | Start frontend, backend, Postgres, and Redis |
| `make down` | Stop local services |
| `make migrate` | Run Alembic migrations |
| `make seed` | Seed users and demo repository metadata |
| `make reset-demo-repos` | Restore demo repos to buggy baseline |
| `make backend-test` | Run backend tests |
| `make backend-lint` | Run Ruff |
| `make backend-typecheck` | Run mypy |
| `make frontend-typecheck` | Run TypeScript checks |
| `make frontend-build` | Build Next.js |
| `make demo-agent-checkout` | Run checkout golden demo in mock mode |
| `make evals` | Run deterministic eval suite |
| `make quality-gate` | Run quality gates |
| `make openai-smoke` | Run a real OpenAI structured-output smoke check |
| `make verify` | Run the full local verification suite |

## OpenAI Mode

Local demos are designed to use OpenAI:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=...
OPENAI_SMALL_MODEL=gpt-5-nano
OPENAI_REASONING_MODEL=gpt-5
OPENAI_REVIEW_MODEL=gpt-5-mini
```

Tests and CI force mock mode so no cloud key is required. The smoke command prints the structured model response but never prints the API key.

## Mock Mode

Mock mode is deterministic and used for:

- backend tests
- GitHub Actions CI
- offline demos
- eval suite
- quality gate

This keeps the repository verifiable without network access or API spend.

## Demo Repositories

| Repository | Stack | Intentional bugs |
| --- | --- | --- |
| `fastapi-todo-buggy` | FastAPI + pytest | todo update/delete/pagination/auth issues |
| `nextjs-checkout-buggy` | TypeScript + Vitest | discount/tax/shipping/coupon issues |
| `python-data-pipeline-buggy` | Python + pytest | CSV quoting/null/date/duplicate issues |
| `react-dashboard-buggy` | React + TypeScript + Vitest | empty chart/filter/a11y/loading issues |

## Security Model

The sandbox accepts parsed command arrays from a strict allowlist. It blocks destructive commands, network fetch tools, SSH tools, privilege changes, Docker-in-sandbox execution, package installs from agent-generated commands, environment dumping, `.env` reads, and unsafe shell operators.

Patch validation blocks path traversal, secret files, lockfile changes, oversized patches, and out-of-repo writes. Security scanning redacts common secret patterns and records findings for review.

Known limitation: this is a local process sandbox for controlled demos, not a hardened multi-tenant VM boundary.

## Verification Evidence

The repository has been verified locally with:

- Docker Compose build and full stack startup.
- Alembic migration inside the backend container.
- Seed script inside the backend container.
- Backend health check through Compose.
- Frontend dashboard check through Compose.
- Playwright screenshot capture of `/dashboard`.
- Backend lint, typecheck, and tests.
- Frontend typecheck and production build.
- Mock eval suite.
- Quality gate.
- Secret scan.
- Repository hygiene scan.
- GitHub Actions CI on the pushed branch.

## Documentation

- [Architecture](docs/architecture.md)
- [Agent workflow](docs/agent-workflow.md)
- [Sandboxing](docs/sandboxing.md)
- [Security](docs/security.md)
- [OpenAI](docs/openai.md)
- [Evals](docs/evals.md)
- [Local development](docs/local-development.md)
- [Docker Compose](docs/docker-compose.md)
- [Demo script](docs/demo-script.md)
- [Final verification](docs/final-verification.md)
- [World-class checklist](docs/world-class-repo-checklist.md)
- [GitHub publishing](docs/github-publishing.md)

## What Is Intentionally Out Of Scope

- Cloud deployment
- Real GitHub write integration
- Auto-merge
- Arbitrary shell execution
- Unrestricted network access from the agent
- Kubernetes or Terraform
- Managed backend platforms

## Contribution Visibility

GitHub contribution graph visibility depends on commits being pushed to GitHub with an author email associated with the GitHub account, plus GitHub’s repository and branch qualification rules.
