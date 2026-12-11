#!/usr/bin/env bash
# Structure and offline checks for the local open-weight skill.
set -euo pipefail
unset CDPATH
ROOT="$(cd -- "$(dirname -- "$0")/.." && pwd)"
SKILL="$ROOT/local-open-weights"
test -f "$SKILL/SKILL.md"
test -f "$SKILL/pins.json"
test -f "$SKILL/requirements-linux.lock.txt"
test -f "$SKILL/fixtures/letters.png"
python3 -m py_compile "$SKILL"/scripts/*.py
PYTHONPATH="$SKILL/scripts${PYTHONPATH:+:$PYTHONPATH}" python3 -m unittest discover -s "$SKILL/test" -p 'test_*.py'
if ! command -v shellcheck >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y shellcheck
fi
shellcheck "$SKILL"/scripts/*.sh
echo "ok local-open-weights thin"
