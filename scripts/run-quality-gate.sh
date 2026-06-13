#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONPATH="$ROOT/backend"

python -m app.security.secret_scan_cli "$ROOT"
python -m app.evals.runner

if git -C "$ROOT" diff --name-only | grep -E '(^|/)\.env$|id_rsa|id_ed25519' >/dev/null; then
  echo "Quality gate failed: forbidden secret-like file changed."
  exit 1
fi

echo "Quality gate passed: secret scan and mock eval suite passed."
