#!/usr/bin/env bash
# Check installed models and record pass or fail.
set -euo pipefail
unset CDPATH
ROOT="$(cd -- "$(dirname -- "$0")/.." && pwd)"
exec python3 "$ROOT/scripts/verify.py" "$@"
