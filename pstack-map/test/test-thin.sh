#!/usr/bin/env bash
# Thin map: credits, not a pstack fork.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
fail=0
ok() { echo "ok  $*"; }
bad() { echo "FAIL $*"; fail=$((fail + 1)); }

need() {
  local p="$1"
  [[ -f "$ROOT/$p" || -d "$ROOT/$p" ]] && ok "exists $p" || bad "missing $p"
}

need plugin.json
need LICENSE
need NOTICE.md
need README.md
need commands/pstack-map.md
need cursor/commands/pstack-map.md
need agents/pstack-map.md
need skills/pstack-map/SKILL.md
need skills/pstack-map/references/map.md
need skills/pstack-map/references/models.md
need skills/pstack-map/references/handover.md
need skills/pstack-map/references/ub-mode.md

# Must not vendor pstack
if [[ -d "$ROOT/skills/poteto-mode" ]]; then bad "poteto-mode vendored"; else ok "no poteto-mode copy"; fi
if [[ -d "$ROOT/playbooks" ]]; then bad "playbooks/ present"; else ok "no playbooks/"; fi
if find "$ROOT" -type d -name 'principle-*' | grep -q .; then bad "principle-* vendored"; else ok "no principle copies"; fi
if [[ -d "$ROOT/c" ]]; then bad "c/ present"; else ok "no c/"; fi
if find "$ROOT" -name '*.rhai' | grep -q .; then bad ".rhai present"; else ok "no rhai"; fi
if [[ -d "$ROOT/hooks" ]] || [[ -f "$ROOT/hooks.json" ]]; then bad "hooks present"; else ok "no hooks"; fi

grep -q '"name": "pstack-map"' "$ROOT/plugin.json" && ok "plugin.json name" || bad "plugin.json name"
grep -qi '"bridge"' "$ROOT/plugin.json" && bad "plugin.json still says bridge" || ok "plugin.json no bridge"
grep -qi 'Lauren Tan\|poteto\|pstack' "$ROOT/plugin.json" && ok "plugin.json credits pstack" || bad "plugin.json missing credit"

grep -q 'Lauren Tan' "$ROOT/NOTICE.md" && ok "NOTICE: Lauren Tan" || bad "NOTICE missing Lauren Tan"
grep -q 'Copyright (c) 2026 Lauren Tan' "$ROOT/NOTICE.md" && ok "NOTICE: pstack copyright" || bad "NOTICE missing pstack copyright"
grep -qi 'does not copy' "$ROOT/NOTICE.md" && ok "NOTICE: does not copy" || bad "NOTICE should refuse copy"
grep -q 'aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb' "$ROOT/NOTICE.md" && ok "NOTICE: upstream SHA" || bad "NOTICE missing upstream SHA"

grep -q 'Lauren Tan' "$ROOT/skills/pstack-map/SKILL.md" && ok "skill credits" || bad "skill missing credit"
grep -qi 'never-block-on-the-human' "$ROOT/skills/pstack-map/SKILL.md" && ok "skill HITL override named" || bad "skill missing HITL override"
grep -qi 'Graphite' "$ROOT/skills/pstack-map/SKILL.md" && ok "skill skips Graphite" || bad "skill missing Graphite skip"
if grep -q 'Prior→Probe→Simulate→Score' "$ROOT/skills/pstack-map/SKILL.md"; then
  bad "skill inlines EVA"
else
  ok "skill does not inline EVA DAG"
fi
grep -qi 'do not copy\|do not paste\|Map; do not copy' "$ROOT/skills/pstack-map/SKILL.md" && ok "skill forbids copy" || bad "skill missing no-copy"

grep -qi 'Lauren Tan' "$ROOT/commands/pstack-map.md" && ok "command credits" || bad "command missing credit"
grep -qi 'do not copy' "$ROOT/commands/pstack-map.md" && ok "command no-copy" || bad "command missing no-copy"
grep -q '\*\*credit\*\*' "$ROOT/commands/pstack-map.md" && ok "command emit credit row" || bad "command missing credit row"

grep -qi 'not a pstack fork' "$ROOT/agents/pstack-map.md" && ok "agent: not a fork" || bad "agent missing not-a-fork"
grep -c '^---' "$ROOT/agents/pstack-map.md" | grep -q '[1-9]' && ok "agent frontmatter" || bad "agent frontmatter"

grep -q 'pstack-models.mdc' "$ROOT/skills/pstack-map/references/models.md" && ok "models: mdc path" || bad "models missing mdc path"
grep -q 'setup-pstack' "$ROOT/skills/pstack-map/references/models.md" && ok "models: upstream pointer" || bad "models missing upstream pointer"
grep -q 'refactoring' "$ROOT/skills/pstack-map/references/models.md" && ok "models: CG coding map" || bad "models missing CG coding map"
grep -q 'aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb' "$ROOT/skills/pstack-map/references/models.md" && ok "models: upstream SHA" || bad "models missing upstream SHA"
grep -q 'claude-opus-5-5-xhigh-fast' "$ROOT/skills/pstack-map/references/models.md" && ok "models: Opus-first default" || bad "models missing Opus-first default"
if grep -q 'hardest tasks' "$ROOT/skills/pstack-map/references/models.md"; then bad "models still names retired hardest tasks"; else ok "models dropped retired hardest tasks"; fi
if grep -q 'e73df471' "$ROOT/skills/pstack-map/references/models.md"; then bad "models still pins e73df471"; else ok "models dropped old pin"; fi

grep -q 'opening-a-pr' "$ROOT/skills/pstack-map/references/map.md" && ok "map: opening-a-pr" || bad "map missing opening-a-pr"
grep -q 'no-prose' "$ROOT/skills/pstack-map/references/map.md" && ok "map: no-prose" || bad "map missing no-prose"
grep -q 'reframe' "$ROOT/skills/pstack-map/references/map.md" && ok "map: reframe" || bad "map missing reframe"
grep -q 'statechart' "$ROOT/skills/pstack-map/references/map.md" && ok "map: statechart" || bad "map missing statechart"
grep -q 'principle-encode-lessons-in-structure' "$ROOT/skills/pstack-map/references/map.md" && ok "map: principles listed" || bad "map missing principles"
if grep -q '| orchestrate |' "$ROOT/skills/pstack-map/references/map.md"; then bad "map still routes removed orchestrate playbook"; else ok "map dropped orchestrate playbook"; fi

grep -q 'contract' "$ROOT/skills/pstack-map/references/handover.md" && ok "handover: contract" || bad "handover missing contract"
grep -q 'hop' "$ROOT/skills/pstack-map/references/handover.md" && ok "handover: hop" || bad "handover missing hop"
grep -q 'worker.md' "$ROOT/skills/pstack-map/references/handover.md" && ok "handover: worker.md" || bad "handover missing worker.md"

stale_rx='claude-fable|composer-2\.5|fable-5-thinking|sol-max.*fable|sol/fable'
if grep -Eiq "$stale_rx" "$ROOT/skills/pstack-map/SKILL.md" "$ROOT/skills/pstack-map/references/map.md" "$ROOT/README.md"; then
  bad "stale hardcoded model slug in pstack-map docs"
else
  ok "no stale model slugs in pstack-map docs"
fi

echo "---"
if [[ "$fail" -ne 0 ]]; then
  echo "$fail failure(s)"
  exit 1
fi
echo "ALL CHECKS PASSED"
exit 0
