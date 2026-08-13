# Security

Authentication uses short-lived JWTs and hashed passwords. Browser sessions are stored only in `HttpOnly`, `SameSite=Strict` cookies; browser code does not receive or persist bearer credentials. `JWT_SECRET_KEY` has no fallback and must be at least 32 characters. Non-local environments require secure cookies. RBAC roles are admin, engineer, reviewer, and viewer, with sensitive routes protected by explicit permission dependencies.

Security controls include:
- command allowlist
- blocked command pattern detection
- path traversal checks
- patch path validation
- secret redaction
- local secret scanning
- audit logs
- human approval gate
- exact-origin rejection for cookie-authenticated cross-origin mutations
- role-change invalidation of stale JWT claims

OpenAI keys are read from local `.env` and are never committed. CI and tests use mock mode.

The local command sandbox is defense in depth, not a multi-tenant isolation boundary. Use disposable network-restricted workers before processing hostile repositories. Demo user seeding is disabled by default, requires an operator-supplied password, and is rejected outside local development.
