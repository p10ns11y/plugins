#!/usr/bin/env bash
# Thin structure check. Docs bytes stay equal to npm @ui-sdk/react@0.1.0-beta.24.
set -euo pipefail
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
DOCS="$ROOT/skills/ui-sdk-react-components/docs"
need=(
  plugin.json
  README.md
  LICENSE
  NOTICE.md
  commands/ui-sdk-react-components.md
  skills/ui-sdk-react-components/SKILL.md
  skills/ui-sdk-react-components/docs/llms.txt
  skills/ui-sdk-react-components/docs/core.md
  skills/ui-sdk-react-components/docs/rendering.md
  skills/ui-sdk-react-components/docs/agents.md
  skills/ui-sdk-react-components/docs/README.md
  skills/ui-sdk-react-components/docs/components/select.md
  skills/ui-sdk-react-components/docs/hooks/async-options.md
  skills/ui-sdk-react-components/docs/hooks/shortcuts.md
)
for f in "${need[@]}"; do
  test -f "$ROOT/$f" || { echo "missing $f"; exit 1; }
done

comp="$(find "$DOCS/components" -name '*.md' -type f | wc -l | tr -d ' ')"
test "$comp" = "55" || { echo "component pages $comp"; exit 1; }
hooks="$(find "$DOCS/hooks" -name '*.md' -type f | wc -l | tr -d ' ')"
test "$hooks" = "2" || { echo "hook pages $hooks"; exit 1; }
files="$(find "$DOCS" -type f | wc -l | tr -d ' ')"
test "$files" = "74" || { echo "docs files $files"; exit 1; }

digest="$(
  python3 - "$DOCS" <<'PY'
import hashlib, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1])
files = sorted(p for p in root.rglob("*") if p.is_file())
h = hashlib.sha256()
for p in files:
    rel = p.relative_to(root).as_posix()
    blob = subprocess.check_output(["git", "hash-object", str(p)], text=True).strip()
    h.update(rel.encode())
    h.update(b"\0")
    h.update(blob.encode())
    h.update(b"\n")
print(h.hexdigest())
PY
)"
test "$digest" = "36e49aca31b280d2f579621f85f70eb80679d14d999b5c56bb116f0387ff9540" || {
  echo "docs digest $digest"
  exit 1
}

lic="$(git -C "$ROOT" hash-object "$ROOT/LICENSE")"
test "$lic" = "c757d46c6f6f0813abdeedae2f936371605777ea" || { echo "LICENSE blob $lic"; exit 1; }

grep -q '"name": "ui-sdk-react-components"' "$ROOT/plugin.json"
grep -q 'Apache-2.0' "$ROOT/plugin.json"
grep -q 'Copyright 2026 Vercel, Inc.' "$ROOT/LICENSE"
grep -q 'Apache License' "$ROOT/LICENSE"

skill="$(cat "$ROOT/skills/ui-sdk-react-components/SKILL.md")"
printf '%s\n' "$skill" | grep -q 'name: ui-sdk-react-components' || { echo "skill name missing"; exit 1; }
printf '%s\n' "$skill" | grep -q '55 components, hooks' || { echo "skill description count missing"; exit 1; }
printf '%s\n' "$skill" | grep -q '55 component pages' || { echo "skill count sentence missing"; exit 1; }
printf '%s\n' "$skill" | grep -q '780 KB' || { echo "skill size sentence missing"; exit 1; }
if printf '%s\n' "$skill" | grep -q '54'; then
  echo "skill still says 54"
  exit 1
fi
printf '%s\n' "$skill" | grep -q '0.1.0-beta.24' || { echo "skill version missing"; exit 1; }

notice="$(cat "$ROOT/NOTICE.md")"
readme="$(cat "$ROOT/README.md")"
for needle in \
  '@ui-sdk/react@0.1.0-beta.24' \
  '0.1.0-beta.24' \
  'Apache-2.0' \
  'vercel-labs/ui'
do
  printf '%s\n' "$notice" | grep -q -F "$needle" || { echo "NOTICE missing $needle"; exit 1; }
  printf '%s\n' "$readme" | grep -q -F "$needle" || { echo "README missing $needle"; exit 1; }
done

python3 - "$ROOT" <<'PY'
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
author = json.loads((root / "plugin.json").read_text())["author"]["name"]
if author != "Vercel":
    raise SystemExit(f"plugin author is {author}")
if "Copyright 2026 Vercel, Inc." not in (root / "LICENSE").read_text():
    raise SystemExit("LICENSE copyright line missing")
PY

grep -q 'skills/ui-sdk-react-components/SKILL.md' "$ROOT/commands/ui-sdk-react-components.md"
echo "ok ui-sdk-react-components thin"
