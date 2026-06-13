# Security

Authentication uses JWTs and hashed passwords. RBAC roles are admin, engineer, reviewer, and viewer.

Security controls include:
- command allowlist
- blocked command pattern detection
- path traversal checks
- patch path validation
- secret redaction
- local secret scanning
- audit logs
- human approval gate

OpenAI keys are read from local `.env` and are never committed. CI and tests use mock mode.
