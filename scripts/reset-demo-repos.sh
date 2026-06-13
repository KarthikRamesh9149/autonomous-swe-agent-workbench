#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

git restore --source=HEAD -- demo-repos
git clean -fd -- demo-repos
echo "Demo repositories restored to the committed buggy baseline."
