#!/usr/bin/env bash
# Thin structure check. Skill bytes stay equal to the upstream git blobs.
set -euo pipefail
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
need=(
  plugin.json
  README.md
  LICENSE
  NOTICE.md
  commands/ui-sdk.md
  skills/ui-sdk/SKILL.md
  skills/ui-sdk/references/agent-ready.md
  skills/ui-sdk/references/build-interface.md
  skills/ui-sdk/references/create-component.md
  skills/ui-sdk/references/patterns.md
  skills/ui-sdk/references/report-a-bug.md
  skills/ui-sdk/references/styles.md
  skills/ui-sdk/references/testing.md
  skills/ui-sdk/references/web-components.md
)
for f in "${need[@]}"; do
  test -f "$ROOT/$f" || { echo "missing $f"; exit 1; }
done

ref_count="$(find "$ROOT/skills/ui-sdk/references" -type f | wc -l | tr -d ' ')"
test "$ref_count" = "8" || { echo "reference count $ref_count"; exit 1; }
skill_count="$(find "$ROOT/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')"
test "$skill_count" = "1" || { echo "skill dir count $skill_count"; exit 1; }

check_blob() {
  local rel="$1" exp="$2" got
  got="$(git -C "$ROOT" hash-object "$ROOT/$rel")"
  if [[ "$got" != "$exp" ]]; then
    echo "blob drift $rel got $got want $exp"
    exit 1
  fi
}

# git blobs from vercel-labs/ui @ c0159a7b85296523d00d1b33225af871ec8062c1
check_blob LICENSE c757d46c6f6f0813abdeedae2f936371605777ea
check_blob skills/ui-sdk/SKILL.md 0a5d689f53829fae5e67c10e64228784d125d5de
check_blob skills/ui-sdk/references/agent-ready.md 99b1276849b7ec6b4b4b24afa937b1e0bc27bff7
check_blob skills/ui-sdk/references/build-interface.md 79c1fc647204434a8b2160d7f9b0ae3f62ea83ec
check_blob skills/ui-sdk/references/create-component.md 02d216bba62219c735c6ed99e9d9dd414bbb55e9
check_blob skills/ui-sdk/references/patterns.md 62bf2f602aff5644fa72f777281ed4697f2bd763
check_blob skills/ui-sdk/references/report-a-bug.md 08206364f85fa748cc30908abff99a5df77a39fa
check_blob skills/ui-sdk/references/styles.md ada0699cb2eb845fadcd4cf60b927befea067e5b
check_blob skills/ui-sdk/references/testing.md e395106834a8cbedaedeed52e47b0f8cb26fc827
check_blob skills/ui-sdk/references/web-components.md eba7ed6c7b4c1550e1167ddd335abfdcb7bd820a

grep -q '"name": "ui-sdk"' "$ROOT/plugin.json"
grep -q 'Apache-2.0' "$ROOT/plugin.json"
grep -q 'Copyright 2026 Vercel, Inc.' "$ROOT/LICENSE"
grep -q 'Apache License' "$ROOT/LICENSE"

notice="$(cat "$ROOT/NOTICE.md")"
readme="$(cat "$ROOT/README.md")"
for needle in \
  'c0159a7b85296523d00d1b33225af871ec8062c1' \
  'Apache-2.0' \
  'npx skills@latest add vercel-labs/ui --skill ui-sdk' \
  'vercel-labs/ui'
do
  printf '%s\n' "$notice" | grep -q -F "$needle" || { echo "NOTICE missing $needle"; exit 1; }
  printf '%s\n' "$readme" | grep -q -F "$needle" || { echo "README missing $needle"; exit 1; }
done

skill="$(cat "$ROOT/skills/ui-sdk/SKILL.md")"
printf '%s\n' "$skill" | grep -q 'name: ui-sdk' || { echo "skill name missing"; exit 1; }
if printf '%s\n' "$skill" | grep -q -F 'npx skills@latest add vercel-labs/ui --skill ui-sdk'; then
  echo "install command leaked into the skill body"
  exit 1
fi
if printf '%s\n' "$skill" | grep -q -F 'c0159a7b85296523d00d1b33225af871ec8062c1'; then
  echo "commit pin leaked into the skill body"
  exit 1
fi

python3 - "$ROOT" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
author = json.loads((root / "plugin.json").read_text())["author"]["name"]
license_text = (root / "LICENSE").read_text()
if author != "Vercel":
    raise SystemExit(f"plugin author is {author}")
if "Copyright 2026 Vercel, Inc." not in license_text:
    raise SystemExit("LICENSE copyright line missing")
PY

grep -q 'skills/ui-sdk/SKILL.md' "$ROOT/commands/ui-sdk.md"
echo "ok ui-sdk thin"
