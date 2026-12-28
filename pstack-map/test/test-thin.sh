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

pj="$(cat "$ROOT/plugin.json")"
echo "$pj" | grep -q '"name": "pstack-map"' && ok "plugin.json name" || bad "plugin.json name"
echo "$pj" | grep -qi '"bridge"' && bad "plugin.json still says bridge" || ok "plugin.json no bridge"
echo "$pj" | grep -qi 'Lauren Tan\|poteto\|pstack' && ok "plugin.json credits pstack" || bad "plugin.json missing credit"

notice="$(cat "$ROOT/NOTICE.md")"
echo "$notice" | grep -q 'Lauren Tan' && ok "NOTICE: Lauren Tan" || bad "NOTICE missing Lauren Tan"
echo "$notice" | grep -q 'Copyright (c) 2026 Lauren Tan' && ok "NOTICE: pstack copyright" || bad "NOTICE missing pstack copyright"
echo "$notice" | grep -qi 'does not copy' && ok "NOTICE: does not copy" || bad "NOTICE should refuse copy"
echo "$notice" | grep -q 'aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb' && ok "NOTICE: upstream SHA" || bad "NOTICE missing upstream SHA"

skill="$(cat "$ROOT/skills/pstack-map/SKILL.md")"
echo "$skill" | grep -q 'Lauren Tan' && ok "skill credits" || bad "skill missing credit"
echo "$skill" | grep -qi 'never-block-on-the-human' && ok "skill HITL override named" || bad "skill missing HITL override"
echo "$skill" | grep -qi 'Graphite' && ok "skill skips Graphite" || bad "skill missing Graphite skip"
if echo "$skill" | grep -q 'Prior→Probe→Simulate→Score'; then
  bad "skill inlines EVA"
else
  ok "skill does not inline EVA DAG"
fi
echo "$skill" | grep -qi 'do not copy\|do not paste\|Map; do not copy' && ok "skill forbids copy" || bad "skill missing no-copy"

cmd="$(cat "$ROOT/commands/pstack-map.md")"
echo "$cmd" | grep -qi 'Lauren Tan' && ok "command credits" || bad "command missing credit"
echo "$cmd" | grep -qi 'do not copy' && ok "command no-copy" || bad "command missing no-copy"
echo "$cmd" | grep -q '\*\*credit\*\*' && ok "command emit credit row" || bad "command missing credit row"

agent="$(cat "$ROOT/agents/pstack-map.md")"
echo "$agent" | grep -qi 'not a pstack fork' && ok "agent: not a fork" || bad "agent missing not-a-fork"
echo "$agent" | grep -c '^---' | grep -q '[1-9]' && ok "agent frontmatter" || bad "agent frontmatter"

models="$(cat "$ROOT/skills/pstack-map/references/models.md")"
echo "$models" | grep -q 'pstack-models.mdc' && ok "models: mdc path" || bad "models missing mdc path"
echo "$models" | grep -q 'setup-pstack' && ok "models: upstream pointer" || bad "models missing upstream pointer"
echo "$models" | grep -q 'refactoring' && ok "models: CG coding map" || bad "models missing CG coding map"
echo "$models" | grep -q 'aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb' && ok "models: upstream SHA" || bad "models missing upstream SHA"
echo "$models" | grep -q 'claude-opus-5-5-xhigh-fast' && ok "models: Opus-first default" || bad "models missing Opus-first default"
if echo "$models" | grep -q 'hardest tasks'; then bad "models still names retired hardest tasks"; else ok "models dropped retired hardest tasks"; fi
if echo "$models" | grep -q 'e73df471'; then bad "models still pins e73df471"; else ok "models dropped old pin"; fi

map="$(cat "$ROOT/skills/pstack-map/references/map.md")"
echo "$map" | grep -q 'opening-a-pr' && ok "map: opening-a-pr" || bad "map missing opening-a-pr"
echo "$map" | grep -q 'no-prose' && ok "map: no-prose" || bad "map missing no-prose"
echo "$map" | grep -q 'reframe' && ok "map: reframe" || bad "map missing reframe"
echo "$map" | grep -q 'statechart' && ok "map: statechart" || bad "map missing statechart"
echo "$map" | grep -q 'principle-encode-lessons-in-structure' && ok "map: principles listed" || bad "map missing principles"
if echo "$map" | grep -q '| orchestrate |'; then bad "map still routes removed orchestrate playbook"; else ok "map dropped orchestrate playbook"; fi

handover="$(cat "$ROOT/skills/pstack-map/references/handover.md")"
echo "$handover" | grep -q 'contract' && ok "handover: contract" || bad "handover missing contract"
echo "$handover" | grep -q 'hop' && ok "handover: hop" || bad "handover missing hop"
echo "$handover" | grep -q 'worker.md' && ok "handover: worker.md" || bad "handover missing worker.md"

stale_rx='claude-fable|composer-2\.5|fable-5-thinking|sol-max.*fable|sol/fable'
scan="$(cat "$ROOT/skills/pstack-map/SKILL.md" "$ROOT/skills/pstack-map/references/map.md" "$ROOT/README.md")"
if echo "$scan" | grep -Eiq "$stale_rx"; then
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
