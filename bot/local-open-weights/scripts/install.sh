#!/usr/bin/env bash
# Install pinned local weights. No root, no token file edits.
set -euo pipefail
unset CDPATH
ROOT="$(cd -- "$(dirname -- "$0")/.." && pwd)"
exec python3 "$ROOT/scripts/install.py" "$@"
