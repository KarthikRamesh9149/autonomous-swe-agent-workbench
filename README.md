# Autonomous SWE Agent Workbench

[![CI](https://github.com/KarthikRamesh9149/autonomous-swe-agent-workbench/actions/workflows/ci.yml/badge.svg)](https://github.com/KarthikRamesh9149/autonomous-swe-agent-workbench/actions/workflows/ci.yml)

A local-first, approval-gated workbench for evaluating and operating software-engineering agents. It combines repository inspection, constrained command execution, patch validation, deterministic evaluation, audit trails, and human review in one reproducible stack.

![Workbench dashboard](docs/assets/dashboard.png)

## What it demonstrates

- A FastAPI control plane and Next.js operator UI backed by PostgreSQL.
- Admin, engineer, reviewer, and viewer roles enforced at the API boundary.
- Short-lived JWT sessions in `HttpOnly`, `SameSite=Strict` cookies; browser code never stores bearer credentials.
- Repository import, task intake, test/security runs, patch review, and explicit approval decisions.
- A command allowlist, bounded output and timeouts, patch path validation, secret detection, and audit events.
- Deterministic mock-agent workflows and golden evals that run without credentials, network calls, or API spend.
- An optional OpenAI provider for operator-initiated experiments.

This is a controlled local workbench, not a hardened multi-tenant execution service. The process sandbox reduces accidental and common malicious actions but is not a VM, container escape boundary, or substitute for disposable workers.

## Architecture

```mermaid
flowchart LR
  Browser["Next.js operator UI"] -->|"HttpOnly session cookie"| API["FastAPI control plane"]
  API --> DB[(PostgreSQL)]
  API --> Audit["Audit and task events"]
  API --> Agent["Bounded agent workflow"]
  Agent --> Provider["Mock or OpenAI provider"]
  Agent --> Sandbox["Command and patch controls"]
  Sandbox --> Repo["Selected local repository"]
  Agent --> Gate["Tests + security + human approval"]
```

Redis is included in Compose for queue-oriented evolution; the current workflow executes synchronously. This distinction is intentional and avoids claiming production worker semantics that are not implemented.

## Security boundary

The API fails at startup unless `JWT_SECRET_KEY` is supplied with at least 32 characters. There is no source-code fallback. Production-like environments also require secure cookies. Login returns user metadata and sets the session cookie; it does not expose the JWT to browser JavaScript. Self-registration always creates a viewer, while privileged roles require trusted database provisioning.

Route permissions separate task mutation, agent execution, tests, security scans, review decisions, audit access, metrics, eval execution, and patch export. A role change invalidates an older token because the signed claim is checked against the current database role.

Primary threats and controls:

| Threat | Control | Residual risk |
| --- | --- | --- |
| Credential theft through XSS | `HttpOnly` cookie; no `localStorage` bearer token | A compromised same-origin app can still act as the user |
| CSRF | `SameSite=Strict` session cookie and explicit CORS origins | Deployments that change site topology must reassess cookie policy |
| Privilege escalation | Viewer-only registration and permission dependencies on sensitive routes | Database administrators remain trusted |
| Arbitrary command execution | Parsed allowlist, blocked patterns, timeout and output caps | Local process isolation is weaker than disposable VMs |
| Repository escape | Resolved paths, patch traversal checks, protected-file rules | Parser and platform edge cases remain in scope for testing |
| Secret leakage | Local secret scan, redaction, `.env` exclusion | Novel secret formats may evade pattern matching |
| Unsafe autonomous publication | Patch remains local and requires a human approval decision | An operator can still approve a harmful change |

See [docs/security.md](docs/security.md) and [docs/sandboxing.md](docs/sandboxing.md) for implementation details.

## Local setup

Prerequisites: Docker with Compose, or Python 3.11+ and Node.js 22+ for split-process development.

```bash
cp .env.example .env
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
# Paste the generated value into JWT_SECRET_KEY in .env.
# Keep AI_PROVIDER=mock for an offline, zero-cost run.
make up
make migrate
```

Open `http://localhost:3000`; the liveness probe is `http://localhost:8000/health`.

Demo accounts are not created by default. To provision the four local-only demo roles, explicitly set `ENABLE_DEMO_SEED=true` and a unique `DEMO_SEED_PASSWORD` of at least 12 characters in `.env`, then run `make seed`. The seed guard refuses this mode outside `APP_ENV=local`. Never reuse that password elsewhere.

## Provider and cost controls

`AI_PROVIDER=mock` is the default recommended path for tests, CI, demonstrations, and evals. It is deterministic and makes no paid calls. OpenAI mode is opt-in: set `AI_PROVIDER=openai`, configure `OPENAI_API_KEY` only in the local environment, choose models, and bound `OPENAI_MAX_OUTPUT_TOKENS` and repair loops. Provider-reported token counts and costs are estimates, not billing records. No OpenAI call is required by `make verify`.

## Verification

```bash
make backend-lint
make backend-typecheck
make backend-test
make frontend-typecheck
make frontend-build
make evals
make security-scan
make quality-gate
make verify
```

The backend suite includes authentication, cookie, role, patch, sandbox, workflow, provider-seam, and eval coverage. The frontend build is a production compilation gate. CI runs only mock-provider paths and has read-only repository permissions. A green suite establishes the tested controls in this repository; it does not establish multi-tenant sandbox isolation or production readiness.

## Operations

- Keep `.env` outside version control and rotate `JWT_SECRET_KEY` through the deployment secret store. Rotation invalidates existing sessions.
- Terminate TLS before enabling any non-local deployment and set `SESSION_COOKIE_SECURE=true`.
- Restrict `CORS_ORIGINS` to the exact UI origins; do not use wildcards with credentials.
- Back up PostgreSQL and retained task/audit artifacts according to local policy.
- Monitor authentication failures, forbidden decisions, sandbox blocks, test failures, security findings, and approval events.
- Treat repository mounts and model outputs as untrusted. Run higher-risk workloads in disposable, network-restricted workers.
- Roll back application code and database migrations together; do not reuse an old JWT secret after suspected compromise.

## Repository map

| Path | Responsibility |
| --- | --- |
| `backend/app/api` | HTTP routes, authentication dependencies, and permission gates |
| `backend/app/agents` | Mock/OpenAI provider seams and bounded workflow |
| `backend/app/sandbox` | Controlled command execution |
| `backend/app/security` | Secret and repository security scanning |
| `backend/app/evals` | Deterministic evaluation suite and quality gate |
| `frontend/app` | Operator workflows and session-based login |
| `demo-repos` | Intentionally buggy, resettable evaluation fixtures |
| `docs` | Architecture, security, development, eval, and operations notes |

## Non-goals

- Unattended merges, pushes, or production deployments.
- A cryptographic or kernel-grade sandbox.
- Multi-tenant identity federation, billing, or hosted control-plane operations.
- Guaranteed correctness of model-generated patches.

Contributions should include focused tests, preserve the mock-only CI path, and document any change to a trust boundary. See [CONTRIBUTING.md](CONTRIBUTING.md).
