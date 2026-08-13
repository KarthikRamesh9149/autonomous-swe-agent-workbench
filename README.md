# Autonomous SWE Agent Workbench

[![CI](https://github.com/KarthikRamesh9149/autonomous-swe-agent-workbench/actions/workflows/ci.yml/badge.svg)](https://github.com/KarthikRamesh9149/autonomous-swe-agent-workbench/actions/workflows/ci.yml)

**A governed execution workbench for software-engineering agents.** Take a repository and issue through inspection, a bounded agent workflow, patch and test evidence, security review, and an explicit human decision—without turning “autonomous” into unattended code changes.

![Operator dashboard for governed SWE-agent work](docs/assets/dashboard.png)

> Built as a local-first product for evaluating and operating SWE agents. It is not a multi-tenant service, VM-grade sandbox, or an unattended merge/push system.

## Why this product exists

An SWE agent is useful only when operators can understand what it changed, what it ran, and who approved the next step. The workbench makes that operating model visible instead of collapsing it into a single chat response.

```mermaid
flowchart LR
  A[Import a local<br/>repository] --> B[Create an issue<br/>and acceptance criteria]
  B --> C[Inspect, plan,<br/>patch, and test]
  C --> D[Review trace, diff,<br/>security, and PR summary]
  D --> E{Human decision}
  E -->|Approve| F[Export patch]
  E -->|Request changes| C
  E -->|Reject| G[Record decision]
```

### Who it is for

| Persona | Job to be done | What the workbench provides |
| --- | --- | --- |
| AI platform engineer | Build a repeatable evaluation and control surface for coding agents. | Provider seams, deterministic evals, task/audit records, role policy, and bounded execution. |
| Forward-deployed engineer | Run a constrained repair workflow against a customer or demo repository and explain every step. | Repository scan, selected files, implementation plan, patch diff, test output, security findings, and export. |
| Engineering / product leader | Evaluate whether an agent is producing reviewable work—not just plausible code. | A human decision point after tests and scans, plus metrics, evals, and audit views. |

## The governed agent workflow

1. **Intake:** capture the issue and acceptance criteria against an imported local repository.
2. **Understand:** scan the repo; select relevant files and record a product-level implementation plan.
3. **Change:** generate a unified diff, validate patch paths, apply it locally, and create a targeted regression test plan.
4. **Verify:** run allowlisted commands with time and output limits; use repair loops within the configured limit when needed.
5. **Review:** inspect the trace, diff, test run, security results, AI review, and generated PR summary.
6. **Decide:** a reviewer approves, rejects, or requests changes. Approval makes a patch available for export; the system does not push or merge it.

The UI intentionally records product-level summaries, not private chain-of-thought.

## Differentiated capabilities

- **Governance is part of the execution path.** Patch export follows a human decision, not an implicit “agent succeeded” state.
- **A complete operator surface.** Repository, task, plan, trace, diff, tests, repair loops, security, review, evals, audit, and metrics are distinct workflow views rather than hidden backend steps.
- **Bounded local execution.** Commands are parsed without a shell, matched to an allowlist, scoped to the selected repository, and capped for time and output; patch paths and protected files are validated.
- **Two modes for two purposes.** A deterministic mock agent supports offline, zero-cost demos and CI. An OpenAI provider is available for operator-initiated experiments.
- **Evaluation fixtures, not empty claims.** Resettable intentionally buggy repositories and task fixtures make the workflow reproducible across frontend, Python, FastAPI, and data-pipeline examples.

## Architecture

```mermaid
flowchart LR
  Browser["Next.js operator UI"] --> API["FastAPI control plane"]
  API --> Auth["HttpOnly session<br/>and RBAC"]
  API --> DB[("PostgreSQL")]
  API --> Audit["Task and audit events"]
  API --> Agent["Bounded agent workflow"]
  Agent --> Provider["Mock or OpenAI provider"]
  Agent --> Sandbox["Parsed commands<br/>and patch controls"]
  Sandbox --> Repo["Selected local repository"]
  Agent --> Evidence["Tests, scan, diff,<br/>review, PR summary"]
  Evidence --> Decision["Human approval decision"]
  Redis[("Redis")] -. "available for queue/cache evolution" .- API
```

FastAPI owns authentication, repository metadata, task lifecycle, sandbox execution, orchestration, scans, evals, and audit logs. PostgreSQL holds durable state. Redis is included in Compose for future queue/cache work; the current agent workflow executes synchronously.

## Tech stack

| Layer | Implementation |
| --- | --- |
| Operator experience | Next.js App Router, TypeScript, Tailwind CSS |
| Control plane | FastAPI, Pydantic, SQLAlchemy, Alembic |
| State | PostgreSQL; Redis provisioned for future queue/cache evolution |
| Agent runtime | Deterministic mock provider or optional OpenAI provider |
| Execution controls | Parsed allowlisted commands, path validation, local secret scan, timeout/output caps |
| Verification | Pytest, Ruff, mypy, TypeScript, deterministic evals, security and quality-gate scripts |

## Quick start: reproducible local mode

**Prerequisites:** Docker with Compose. For split-process development, use Python 3.11+ and Node.js 22+.

```bash
cp .env.example .env
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

Paste the generated value into `JWT_SECRET_KEY` in `.env`. For the offline, no-cost path, also set:

```env
AI_PROVIDER=mock
ENABLE_DEMO_SEED=true
DEMO_SEED_PASSWORD=<unique local password of at least 12 characters>
```

Start the Compose stack in one terminal. Once PostgreSQL is healthy, run the migration and explicit local-only demo seed from another terminal:

```bash
make up
```

```bash
make migrate
make seed
```

Open <http://localhost:3000>; the backend liveness probe is <http://localhost:8000/health>. `ENABLE_DEMO_SEED` is rejected outside `APP_ENV=local`; never reuse its password.

## Operator walkthrough

1. Sign in with a seeded local role, then open **Repositories** and select a resettable demo repo.
2. Create a task with the issue and acceptance criteria, then run the repository scan.
3. Start the agent in mock mode to inspect selected files, the plan, generated regression test, and patch diff without API spend.
4. Review test output, repair-loop state, security findings, and the PR summary / AI code review.
5. Use the task **Review** view to approve, reject, or request changes. Only after approval can you export the local patch.
6. Visit **Evals**, **Audit Logs**, and **Metrics** to assess the workflow across tasks.

The included `demo-repos` are intentionally buggy and resettable. Use `make reset-demo-repos` to restore them before another evaluation run.

## Product decisions and trade-offs

| Decision | Benefit | Deliberate limit |
| --- | --- | --- |
| Human approval before patch export | The agent’s work remains a reviewable proposal, not an unattended repository mutation. | A human can still make a poor approval decision. |
| Deterministic mock agent and fixtures | Offline, reproducible verification with no provider account or spend. | Mock behavior is not evidence of live-model quality. |
| Parsed local-process controls rather than free shell access | Reduces accidental and common malicious commands while retaining a practical demo workflow. | This is not VM/container isolation; use disposable, network-restricted workers for higher-risk jobs. |
| PostgreSQL-backed task/evidence state | Preserves lifecycle, test, scan, evaluation, and approval records. | This repository does not implement hosted tenancy or identity federation. |

## Proof you can reproduce

The repo’s proof is executable. It includes task fixtures, resettable demo repositories, deterministic mock-agent paths, and a checked-in mock evaluation report—not a made-up leaderboard in the README.

```bash
make backend-lint
make backend-typecheck
make backend-test
make frontend-typecheck
make frontend-build
make demo-agent-checkout
make evals
make security-scan
make quality-gate
make verify
```

CI uses mock-provider paths and read-only repository permissions. A passing suite establishes the tested controls in this repository; it does not establish production readiness, multi-tenant isolation, or guaranteed correctness of model-generated patches.

## Trust features and operational boundaries

Authentication uses short-lived JWT sessions in `HttpOnly`, `SameSite=Strict` cookies; browser code does not store bearer credentials. The API fails fast without a sufficiently long `JWT_SECRET_KEY`. Roles (`admin`, `engineer`, `reviewer`, `viewer`) are checked at the API boundary, and registration produces only viewer accounts.

For a non-local deployment, terminate TLS, set `SESSION_COOKIE_SECURE=true`, restrict `CORS_ORIGINS` to exact UI origins, use a deployment secret store, back up PostgreSQL, and treat repository mounts and model output as untrusted. Rotate a suspected-compromised JWT secret rather than reusing it; existing sessions will be invalidated.

See [security](docs/security.md), [sandboxing](docs/sandboxing.md), and the full [agent workflow](docs/agent-workflow.md).

## Documentation

- [Architecture](docs/architecture.md)
- [Local development](docs/local-development.md)
- [Docker Compose](docs/docker-compose.md)
- [Evaluations](docs/evals.md)
- [OpenAI mode](docs/openai.md)
- [Demo script](docs/demo-script.md)
- [Final verification](docs/final-verification.md)

## Non-goals

- Unattended merges, pushes, or production deployments.
- Cryptographic or kernel-grade sandboxing.
- Multi-tenant identity federation, billing, or hosted control-plane operation.
- Guaranteed correctness of model-generated patches.
