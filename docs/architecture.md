# Architecture

The workbench is a local-first full-stack product.

## System

Next.js renders the operator UI. FastAPI owns auth, RBAC, repository metadata, task lifecycle, sandbox execution, agent orchestration, security scans, evals, and audit logs. PostgreSQL stores durable state. Redis is available for queue/cache extensions.

## Backend

Backend modules are separated into API routers, core security/RBAC, SQLAlchemy models, services, sandbox execution, security scanning, evals, and agent orchestration.

## Frontend

The frontend uses Next.js App Router, TypeScript, Tailwind, and small reusable components. Pages map directly to operator workflows: repositories, tasks, traces, diffs, tests, security, review, evals, and admin.

## Database

Tables use UUID strings and timestamp fields. Event tables preserve traceability for task events, agent steps, audit logs, test runs, security runs, eval cases, and review decisions.

## Sandbox

Sandbox execution is intentionally narrow: allowlisted commands only, parsed without a shell, scoped to the selected repository, timeout-limited, output-limited, and redacted.
