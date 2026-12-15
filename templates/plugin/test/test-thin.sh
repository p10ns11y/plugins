#!/usr/bin/env bash
# Checks that the skill file still has the writing shape.
set -euo pipefail
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
skill=$(find "$ROOT/skills" -name SKILL.md -print -quit)
test -n "$skill"
grep -q 'Why this exists' "$skill"
grep -q 'Why:' "$skill"
grep -q 'Done when:' "$skill"
echo "ok writing shape"
