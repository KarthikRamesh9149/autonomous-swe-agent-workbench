# Sandboxing

Allowed command families include `pytest`, `python -m pytest`, `npm test`, `npm run test`, `npm run build`, `npm run lint`, `npm run typecheck`, `vitest`, `jest`, `playwright test`, `ruff check`, `mypy`, `bandit`, `semgrep`, `npm audit`, `git diff`, `git status`, and `rg`.

Blocked families include destructive file deletion, network fetch tools, SSH tools, privilege changes, Docker-in-sandbox execution, package installs from agent-generated commands, environment dumping, `.env` reads, and unsafe shell operators.

Patch validation blocks path traversal, secret files, oversized patches, and lockfile changes unless explicitly approved in future policy.

Known limitation: this is a local process sandbox, not a VM or kernel isolation boundary.
